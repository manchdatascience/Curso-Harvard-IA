import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    
    # Obtener la ruta del corpus (puede ser relativa o absoluta)
    corpus_path = sys.argv[1]
    
    # Verificar si la ruta existe
    if not os.path.exists(corpus_path):
        sys.exit(f"Error: The path '{corpus_path}' does not exist.")
    
    corpus = crawl(corpus_path)
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """
    N = len(corpus)
    probabilities = {}
    
    # Get links from current page
    links = corpus[page]
    
    # If page has no outgoing links, treat as links to all pages (including itself)
    if len(links) == 0:
        links = set(corpus.keys())
    
    # Base probability from random choice (1-damping_factor)/N for all pages
    random_prob = (1 - damping_factor) / N
    
    # Initialize all pages with random probability
    for p in corpus:
        probabilities[p] = random_prob
    
    # Add probability from following links
    link_prob = damping_factor / len(links)
    for link in links:
        probabilities[link] += link_prob
    
    return probabilities


def sample_pagerank(corpus, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    N = len(corpus)
    page_counts = {page: 0 for page in corpus}
    
    # Generate first sample randomly from all pages
    current_page = random.choice(list(corpus.keys()))
    page_counts[current_page] += 1
    
    # Generate remaining n-1 samples
    for _ in range(n - 1):
        # Get transition probabilities from current page
        probs = transition_model(corpus, current_page, damping_factor)
        
        # Choose next page based on probability distribution
        # Convert dictionary to lists for random.choices
        pages = list(probs.keys())
        weights = [probs[page] for page in pages]
        current_page = random.choices(pages, weights=weights)[0]
        
        # Increment count for chosen page
        page_counts[current_page] += 1
    
    # Calculate PageRank as proportion of visits
    page_ranks = {page: count / n for page, count in page_counts.items()}
    
    return page_ranks


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    N = len(corpus)
    
    # Initialize each page with rank 1/N
    page_ranks = {page: 1 / N for page in corpus}
    
    # Precompute which pages link to each page
    # For each page, find all pages that link to it
    links_to = {page: set() for page in corpus}
    for page in corpus:
        # If page has no links, treat as linking to all pages (including itself)
        if len(corpus[page]) == 0:
            # This page links to all pages
            for target in corpus:
                links_to[target].add(page)
        else:
            for target in corpus[page]:
                links_to[target].add(page)
    
    # Iterate until convergence
    while True:
        new_ranks = {}
        max_change = 0
        
        for page in corpus:
            # Calculate new PageRank using formula
            # Part 1: Random probability (1-d)/N
            random_part = (1 - damping_factor) / N
            
            # Part 2: Sum over pages that link to this page
            link_sum = 0
            for linking_page in links_to[page]:
                # Get number of links from the linking page
                num_links = len(corpus[linking_page])
                if num_links == 0:
                    # If page has no links, treat as linking to all pages
                    num_links = N
                link_sum += page_ranks[linking_page] / num_links
            
            new_rank = random_part + damping_factor * link_sum
            new_ranks[page] = new_rank
            
            # Track the maximum change
            change = abs(new_rank - page_ranks[page])
            if change > max_change:
                max_change = change
        
        # Update ranks for next iteration
        page_ranks = new_ranks
        
        # Check for convergence (no change > 0.001)
        if max_change < 0.001:
            break
    
    return page_ranks


if __name__ == "__main__":
    main()