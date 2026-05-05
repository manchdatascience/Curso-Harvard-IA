import csv
import itertools
import sys

PROBS = {
    "gene": {
        2: 0.01,
        1: 0.03,
        0: 0.96
    },
    "trait": {
        2: {
            True: 0.65,
            False: 0.35
        },
        1: {
            True: 0.56,
            False: 0.44
        },
        0: {
            True: 0.01,
            False: 0.99
        }
    },
    "mutation": 0.01
}

def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Compute and return a joint probability.
    """
    def get_gene_count(person):
        if person in two_genes:
            return 2
        elif person in one_gene:
            return 1
        else:
            return 0
    
    def probability_of_genes(person, gene_count):
        mother = people[person]["mother"]
        father = people[person]["father"]
        
        if mother is None and father is None:
            return PROBS["gene"][gene_count]
        
        mother_count = get_gene_count(mother)
        father_count = get_gene_count(father)
        
        def prob_inherit(parent_count):
            if parent_count == 0:
                return PROBS["mutation"]
            elif parent_count == 1:
                return 0.5
            else:
                return 1 - PROBS["mutation"]
        
        def prob_no_inherit(parent_count):
            return 1 - prob_inherit(parent_count)
        
        if gene_count == 0:
            return prob_no_inherit(mother_count) * prob_no_inherit(father_count)
        elif gene_count == 1:
            return (prob_inherit(mother_count) * prob_no_inherit(father_count) +
                   prob_no_inherit(mother_count) * prob_inherit(father_count))
        else:
            return prob_inherit(mother_count) * prob_inherit(father_count)
    
    def probability_of_trait(person, gene_count, has_trait):
        if has_trait:
            return PROBS["trait"][gene_count][True]
        else:
            return PROBS["trait"][gene_count][False]
    
    joint_prob = 1.0
    
    for person in people:
        gene_count = get_gene_count(person)
        has_trait = person in have_trait
        
        prob_gene = probability_of_genes(person, gene_count)
        prob_trait = probability_of_trait(person, gene_count, has_trait)
        
        joint_prob *= prob_gene * prob_trait
    
    return joint_prob


def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Add to the probability distribution a new joint probability p.
    """
    for person in probabilities:
        if person in two_genes:
            probabilities[person]["gene"][2] += p
        elif person in one_gene:
            probabilities[person]["gene"][1] += p
        else:
            probabilities[person]["gene"][0] += p
        
        if person in have_trait:
            probabilities[person]["trait"][True] += p
        else:
            probabilities[person]["trait"][False] += p


def normalize(probabilities):
    """
    Update `probabilities` such that each probability distribution
    is normalized (i.e., sums to 1, with relative proportions the same).
    """
    for person in probabilities:
        gene_sum = (probabilities[person]["gene"][0] + 
                   probabilities[person]["gene"][1] + 
                   probabilities[person]["gene"][2])
        if gene_sum > 0:
            for i in range(3):
                probabilities[person]["gene"][i] /= gene_sum
        
        trait_sum = (probabilities[person]["trait"][True] + 
                    probabilities[person]["trait"][False])
        if trait_sum > 0:
            probabilities[person]["trait"][True] /= trait_sum
            probabilities[person]["trait"][False] /= trait_sum


def load_data(filename):
    """
    Load gene and trait data from a file into a dictionary.
    """
    data = dict()
    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"]
            data[name] = {
                "name": name,
                "mother": row["mother"] if row["mother"] != "" else None,
                "father": row["father"] if row["father"] != "" else None,
                "trait": (True if row["trait"] == "1" else
                         False if row["trait"] == "0" else None)
            }
    return data


def main():
    # Check for proper usage
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")
    
    people = load_data(sys.argv[1])
    
    # Keep track of gene and trait probabilities for each person
    probabilities = {
        person: {
            "gene": {
                2: 0,
                1: 0,
                0: 0
            },
            "trait": {
                True: 0,
                False: 0
            }
        }
        for person in people
    }
    
    # Loop over all sets of people who might have the trait
    names = list(people.keys())
    for has_trait in itertools.product([True, False], repeat=len(names)):
        have_trait_set = set()
        for i, name in enumerate(names):
            if has_trait[i]:
                have_trait_set.add(name)
        
        # Loop over all sets of people who might have one gene or two genes
        for one_gene in itertools.product([True, False], repeat=len(names)):
            one_gene_set = set()
            for i, name in enumerate(names):
                if one_gene[i]:
                    one_gene_set.add(name)
            
            for two_genes in itertools.product([True, False], repeat=len(names)):
                two_genes_set = set()
                for i, name in enumerate(names):
                    if two_genes[i]:
                        two_genes_set.add(name)
                
                # Skip if contradictory
                if two_genes_set & one_gene_set:
                    continue
                
                p = joint_probability(people, one_gene_set, two_genes_set, have_trait_set)
                update(probabilities, one_gene_set, two_genes_set, have_trait_set, p)
    
    # Normalize probabilities
    normalize(probabilities)
    
    # Print results
    for person in people:
        print(f"{person}:")
        print(f"  Gene:")
        print(f"    2: {probabilities[person]['gene'][2]:.4f}")
        print(f"    1: {probabilities[person]['gene'][1]:.4f}")
        print(f"    0: {probabilities[person]['gene'][0]:.4f}")
        print(f"  Trait:")
        print(f"    True: {probabilities[person]['trait'][True]:.4f}")
        print(f"    False: {probabilities[person]['trait'][False]:.4f}")


if __name__ == "__main__":
    main()
