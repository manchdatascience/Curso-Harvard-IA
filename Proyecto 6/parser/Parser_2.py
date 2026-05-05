import nltk
import sys
import re

TERMINALS = """
Adj -> "country" | "dreadful" | "enigmatical" | "little" | "moist" | "red"
Adj -> "wooden"
Adv -> "never" | "here" | "always" | "today" | "well" | "there" | "here"
Conj -> "and" | "or" | "but" | "so" | "yet" | "for" | "nor"
Det -> "a" | "an" | "the" | "this" | "that" | "these" | "those" | "my" | "your" | "his" | "her"
Det -> "our" | "their" | "every" | "some" | "any" | "no" | "each" | "either" | "neither"
N -> "armchair" | "companion" | "day" | "door" | "hand" | "he" | "himself" | "holmes" | "home" | "i"
N -> "mess" | "paint" | "she" | "sir" | "study" | "tea" | "walk" | "we" | "woman" | "work" | "you"
N -> "brother" | "child" | "children" | "friend" | "gentleman" | "life" | "man" | "men" | "reasoning" | "sat"
N -> "science" | "step" | "thing" | "time" | "truth" | "year" | "afternoon" | "evening" | "morning" | "night"
N -> "April" | "August" | "December" | "February" | "January" | "July" | "June" | "March" | "May" | "November"
N -> "October" | "September" | "Monday" | "Tuesday" | "Wednesday" | "Thursday" | "Friday" | "Saturday" | "Sunday"
P -> "above" | "across" | "against" | "at" | "before" | "behind" | "below" | "beneath" | "beside" | "between"
P -> "by" | "down" | "for" | "from" | "in" | "inside" | "into" | "near" | "of" | "off" | "on" | "out" | "outside"
P -> "over" | "through" | "to" | "under" | "with" | "without"
V -> "arrived" | "chuckled" | "had" | "happen" | "is" | "satisfied" | "sat" | "said" | "was" | "were" | "will" | "be"
V -> "consider" | "find" | "get" | "give" | "go" | "have" | "know" | "look" | "make" | "see" | "seem" | "take" | "tell"
V -> "ask" | "become" | "bring" | "call" | "change" | "come" | "do" | "feel" | "follow" | "keep" | "leave" | "let"
V -> "like" | "live" | "mean" | "need" | "offer" | "pay" | "prove" | "put" | "run" | "send" | "show" | "speak" | "stand"
V -> "talk" | "turn" | "understand" | "use" | "wait" | "want" | "work" | "write"
"""

NONTERMINALS = """
S -> NP VP
NP -> N | Det N | Adj N | N PP | NP PP | NP Conj NP
VP -> V | V NP | V PP | V NP PP
PP -> P NP
"""

def preprocess(sentence):
    """
    Convert sentence to a list of lowercased, tokenized words.
    Exclude words that don't contain at least one alphabetic character.
    """
    # Tokenize the sentence
    tokens = nltk.word_tokenize(sentence)
    
    # Filter and lowercase
    processed = []
    for token in tokens:
        # Check if token contains at least one alphabetic character
        if re.search(r'[a-zA-Z]', token):
            processed.append(token.lower())
    
    return processed

def np_chunk(tree):
    """
    Return a list of all noun phrase chunks in the sentence tree.
    A noun phrase chunk is defined as a noun phrase that doesn't
    contain other noun phrases within it.
    """
    chunks = []
    
    # Check all subtrees
    for subtree in tree.subtrees():
        # If this is an NP node
        if subtree.label() == "NP":
            # Check if it contains any NP as a child (not including itself)
            has_np_child = False
            for child in subtree:
                if isinstance(child, nltk.tree.Tree) and child.label() == "NP":
                    has_np_child = True
                    break
            
            # If it doesn't contain any NP child, it's a chunk
            if not has_np_child:
                chunks.append(subtree)
    
    return chunks

def main():
    # Load the grammar
    if len(sys.argv) == 2:
        with open(sys.argv[1]) as f:
            sentence = f.read()
    else:
        sentence = input("Sentence: ")

    # Preprocess the sentence
    words = preprocess(sentence)

    # Create the grammar
    grammar = nltk.CFG.fromstring(NONTERMINALS + TERMINALS)
    parser = nltk.ChartParser(grammar)

    # Attempt to parse the sentence
    try:
        trees = list(parser.parse(words))
    except ValueError as e:
        print(f"Could not parse sentence: {e}")
        return

    if not trees:
        print("Could not parse sentence.")
        return

    # Print the first tree
    trees[0].pretty_print()

    # Extract noun phrase chunks
    chunks = np_chunk(trees[0])
    print("\nNoun Phrase Chunks")
    for chunk in chunks:
        # Print the words in the chunk
        words = [leaf for leaf in chunk.leaves()]
        print(" ".join(words))

if __name__ == "__main__":
    main()