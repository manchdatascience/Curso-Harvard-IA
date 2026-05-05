from crossword import *
from itertools import chain
import sys

class CrosswordCreator:
    def __init__(self, crossword):
        self.crossword = crossword
        self.domains = {
            var: set(crossword.words.copy())
            for var in crossword.variables
        }

    def letter_grid(self, assignment):
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        w, h = draw.textsize(letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2)),
                            letters[i][j], fill="black", font=font
                        )
        img.save(filename)

    def solve(self):
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that don't match the variable's length.)
        """
        for var in self.domains:
            to_remove = set()
            for word in self.domains[var]:
                if len(word) != var.length:
                    to_remove.add(word)
            self.domains[var] -= to_remove

    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        Remove values from `self.domains[x]` for which there is no
        possible value in `self.domains[y]` that satisfies the overlap constraint.
        Return True if a revision was made.
        """
        revised = False
        overlap = self.crossword.overlaps.get((x, y))
        
        if overlap is None:
            return False
        
        i, j = overlap
        
        to_remove = set()
        for word_x in self.domains[x]:
            has_match = False
            for word_y in self.domains[y]:
                if word_x[i] == word_y[j]:
                    has_match = True
                    break
            if not has_match:
                to_remove.add(word_x)
        
        if to_remove:
            self.domains[x] -= to_remove
            revised = True
        
        return revised

    def ac3(self, arcs=None):
        """
        Enforce arc consistency for the problem.
        Use the AC3 algorithm with an initial queue of arcs.
        Return True if arc consistency is achieved, False otherwise.
        """
        if arcs is None:
            queue = [(x, y) for x in self.crossword.variables 
                    for y in self.crossword.variables 
                    if x != y and self.crossword.overlaps.get((x, y)) is not None]
        else:
            queue = arcs.copy()
        
        while queue:
            x, y = queue.pop(0)
            if self.revise(x, y):
                if len(self.domains[x]) == 0:
                    return False
                for z in self.crossword.neighbors(x):
                    if z != y:
                        queue.append((z, x))
        
        return True

    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (all variables assigned).
        """
        return len(assignment) == len(self.crossword.variables)

    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (satisfies all constraints).
        """
        # Check all values are distinct
        values = list(assignment.values())
        if len(values) != len(set(values)):
            return False
        
        # Check each variable's assigned value has the correct length
        for var, word in assignment.items():
            if len(word) != var.length:
                return False
        
        # Check no conflicts between neighboring variables
        for var1, word1 in assignment.items():
            for var2, word2 in assignment.items():
                if var1 != var2:
                    overlap = self.crossword.overlaps.get((var1, var2))
                    if overlap is not None:
                        i, j = overlap
                        if word1[i] != word2[j]:
                            return False
        
        return True

    def order_domain_values(self, var, assignment):
        """
        Return a list of values in `self.domains[var]` ordered by 
        the least-constraining values heuristic.
        """
        def count_constrained(value):
            count = 0
            for neighbor in self.crossword.neighbors(var):
                if neighbor not in assignment:
                    overlap = self.crossword.overlaps.get((var, neighbor))
                    if overlap is not None:
                        i, j = overlap
                        for neighbor_val in self.domains[neighbor]:
                            if value[i] != neighbor_val[j]:
                                count += 1
            return count
        
        values = list(self.domains[var])
        values.sort(key=lambda v: count_constrained(v))
        return values

    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable with the minimum remaining value heuristic,
        breaking ties using the degree heuristic.
        """
        unassigned = [var for var in self.crossword.variables if var not in assignment]
        
        # Sort by (domain size, -number of neighbors)
        unassigned.sort(key=lambda var: (
            len(self.domains[var]), 
            -len(self.crossword.neighbors(var))
        ))
        
        return unassigned[0]

    def backtrack(self, assignment):
        """
        Use backtracking search to find a complete assignment.
        Return the complete assignment if found, None otherwise.
        """
        if self.assignment_complete(assignment):
            return assignment
        
        var = self.select_unassigned_variable(assignment)
        
        for value in self.order_domain_values(var, assignment):
            assignment[var] = value
            
            if self.consistent(assignment):
                # Save domains for backtracking
                saved_domains = {v: set(self.domains[v]) for v in self.domains}
                
                # Forward checking: make arcs consistent
                if self.ac3([(var, neighbor) for neighbor in self.crossword.neighbors(var)]):
                    result = self.backtrack(assignment)
                    if result is not None:
                        return result
                
                # Restore domains before backtracking
                self.domains = saved_domains
            
            del assignment[var]
        
        return None

def main():
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")
    
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None
    
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()
    
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)

if __name__ == "__main__":
    main()