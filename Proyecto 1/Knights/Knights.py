from logic import *

# Characters
AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")

BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")

CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Symbols for what A said (used in Puzzle 3) - DEFINIR ANTES DE USAR
SA_knight = Symbol("A said 'I am a knight'")
SA_knave = Symbol("A said 'I am a knave'")

# Puzzle 0
# A says: "I am both a knight and a knave."
knowledge0 = And(
    Or(AKnight, AKnave),
    Not(And(AKnight, AKnave)),
    Implication(AKnight, And(AKnight, AKnave)),
    Implication(AKnave, Not(And(AKnight, AKnave)))
)

# Puzzle 1
# A says: "We are both knaves."
# B says nothing.
knowledge1 = And(
    Or(AKnight, AKnave), Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave), Not(And(BKnight, BKnave)),
    Implication(AKnight, And(AKnave, BKnave)),
    Implication(AKnave, Not(And(AKnave, BKnave)))
)

# Puzzle 2
# A says: "We are the same kind."
# B says: "We are of different kinds."
knowledge2 = And(
    Or(AKnight, AKnave), Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave), Not(And(BKnight, BKnave)),
    
    Implication(AKnight, Or(And(AKnight, BKnight), And(AKnave, BKnave))),
    Implication(AKnave, Not(Or(And(AKnight, BKnight), And(AKnave, BKnave)))),
    
    Implication(BKnight, Or(And(AKnight, BKnave), And(AKnave, BKnight))),
    Implication(BKnave, Not(Or(And(AKnight, BKnave), And(AKnave, BKnight))))
)

# Puzzle 3
# A says either "I am a knight" or "I am a knave", but we don't know which.
# B says: "A said 'I am a knave'."
# B then says: "C is a knave."
# C says: "A is a knight."
knowledge3 = And(
    # Structure
    Or(AKnight, AKnave), Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave), Not(And(BKnight, BKnave)),
    Or(CKnight, CKnave), Not(And(CKnight, CKnave)),
    
    # Exactly one of SA_knight, SA_knave is true
    Or(And(SA_knight, Not(SA_knave)), And(Not(SA_knight), SA_knave)),
    
    # If A said "I am a knight", then his statement is AKnight
    Implication(SA_knight, 
        And(Implication(AKnight, AKnight), Implication(AKnave, Not(AKnight)))),
    
    # If A said "I am a knave", then his statement is AKnave
    Implication(SA_knave,
        And(Implication(AKnight, AKnave), Implication(AKnave, Not(AKnave)))),
    
    # B says: "A said 'I am a knave'"
    Implication(BKnight, SA_knave),
    Implication(BKnave, Not(SA_knave)),
    
    # B says: "C is a knave"
    Implication(BKnight, CKnave),
    Implication(BKnave, Not(CKnave)),
    
    # C says: "A is a knight"
    Implication(CKnight, AKnight),
    Implication(CKnave, Not(AKnight))
)

def main():
    # Run model checking for each puzzle
    puzzles = [
        ("Puzzle 0", knowledge0, [AKnight, AKnave]),
        ("Puzzle 1", knowledge1, [AKnight, AKnave, BKnight, BKnave]),
        ("Puzzle 2", knowledge2, [AKnight, AKnave, BKnight, BKnave]),
        ("Puzzle 3", knowledge3, [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave])
    ]
    
    for name, knowledge, symbols in puzzles:
        print(f"{name}:")
        for symbol in symbols:
            if model_check(knowledge, symbol):
                print(f"    {symbol}")

if __name__ == "__main__":
    main()