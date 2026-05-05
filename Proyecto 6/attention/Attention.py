def get_mask_token_index(mask_token_id, inputs):
    """
    Return the index of the mask token in the input sequence.
    
    Args:
        mask_token_id (int): The ID of the mask token
        inputs (BatchEncoding): Tokenizer-generated inputs
    
    Returns:
        int: Index of the mask token (0-indexed), or None if not found
    """
    # Get the input IDs from the BatchEncoding
    input_ids = inputs['input_ids'][0]  # First sequence in the batch
    
    # Search for the mask token ID
    for i, token_id in enumerate(input_ids):
        if token_id == mask_token_id:
            return i
    
    # If not found, return None
    return None


def get_color_for_attention_score(attention_score):
    """
    Convert an attention score to an RGB color triple.
    
    Args:
        attention_score (float): Attention score between 0 and 1
    
    Returns:
        tuple: RGB triple (r, g, b) where r=g=b for grayscale
    """
    # Scale the attention score to 0-255 range
    # Using rounding for integer conversion
    intensity = int(round(attention_score * 255))
    
    # Return grayscale color
    return (intensity, intensity, intensity)

def visualize_attentions(tokens, attentions):
    """
    Generate attention diagrams for all attention heads and layers.
    
    Args:
        tokens (list): List of token strings
        attentions (tuple): Tuple of tensors containing attention scores
    """
    # attentions is a tuple where each element is a tensor for a layer
    # Each tensor has shape: (1, num_heads, seq_len, seq_len)
    
    # Iterate over all layers
    for layer_idx, layer_attention in enumerate(attentions):
        # layer_attention shape: (1, num_heads, seq_len, seq_len)
        num_heads = layer_attention.shape[1]
        
        # Iterate over all heads in this layer
        for head_idx in range(num_heads):
            # Extract attention scores for this specific head
            # Remove the batch dimension with [0]
            attention_scores = layer_attention[0][head_idx]
            
            # Generate diagram (generate_diagram is provided in the distribution code)
            generate_diagram(
                layer_idx + 1,  # layer number (1-indexed)
                head_idx + 1,   # head number (1-indexed)
                tokens,
                attention_scores,
                get_color_for_attention_score
            )