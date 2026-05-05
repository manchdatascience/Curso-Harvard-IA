import csv
import sys

from sklearn.neighbors import KNeighborsClassifier


def load_data(filename):
    """
    Load shopping data from a CSV file.
    
    Returns a tuple (evidence, labels) where evidence is a list of 
    feature lists (one per data point) and labels is a list of 
    corresponding labels (0 or 1).
    """
    evidence = []
    labels = []
    
    # Month mapping
    month_mapping = {
        'Jan': 0, 'Feb': 1, 'Mar': 2, 'Apr': 3, 'May': 4, 'June': 5,
        'Jul': 6, 'Aug': 7, 'Sep': 8, 'Oct': 9, 'Nov': 10, 'Dec': 11
    }
    
    with open(filename, 'r') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            # Convert each column to appropriate type
            evidence_row = [
                int(row['Administrative']),
                float(row['Administrative_Duration']),
                int(row['Informational']),
                float(row['Informational_Duration']),
                int(row['ProductRelated']),
                float(row['ProductRelated_Duration']),
                float(row['BounceRates']),
                float(row['ExitRates']),
                float(row['PageValues']),
                float(row['SpecialDay']),
                month_mapping[row['Month']],
                int(row['OperatingSystems']),
                int(row['Browser']),
                int(row['Region']),
                int(row['TrafficType']),
                1 if row['VisitorType'] == 'Returning_Visitor' else 0,
                1 if row['Weekend'] == 'TRUE' else 0
            ]
            evidence.append(evidence_row)
            
            # Convert label
            labels.append(1 if row['Revenue'] == 'TRUE' else 0)
    
    return evidence, labels


def train_model(evidence, labels):
    """
    Train a k-nearest neighbor classifier (k=1) on the provided data.
    
    Returns a KNeighborsClassifier fitted to the training data.
    """
    model = KNeighborsClassifier(n_neighbors=1)
    model.fit(evidence, labels)
    return model


def evaluate(labels, predictions):
    """
    Calculate sensitivity and specificity for the given predictions.
    
    Sensitivity = true positives / (true positives + false negatives)
    Specificity = true negatives / (true negatives + false positives)
    
    Returns a tuple (sensitivity, specificity) as floating-point values.
    """
    true_positives = 0
    false_negatives = 0
    true_negatives = 0
    false_positives = 0
    
    for true_label, predicted_label in zip(labels, predictions):
        if true_label == 1 and predicted_label == 1:
            true_positives += 1
        elif true_label == 1 and predicted_label == 0:
            false_negatives += 1
        elif true_label == 0 and predicted_label == 0:
            true_negatives += 1
        elif true_label == 0 and predicted_label == 1:
            false_positives += 1
    
    sensitivity = true_positives / (true_positives + false_negatives)
    specificity = true_negatives / (true_negatives + false_positives)
    
    return sensitivity, specificity


def main():
    # Check command-line arguments
    if len(sys.argv) != 2:
        sys.exit("Usage: python shopping.py shopping.csv")
    
    # Load data from spreadsheet and split into train and test sets
    evidence, labels = load_data(sys.argv[1])
    X_train, X_test, y_train, y_test = train_test_split(
        evidence, labels, test_size=0.4, random_state=0
    )
    
    # Train model and make predictions
    model = train_model(X_train, y_train)
    predictions = model.predict(X_test)
    sensitivity, specificity = evaluate(y_test, predictions)
    
    # Print results
    print(f"Correct: {(y_test == predictions).sum()}")
    print(f"Incorrect: {(y_test != predictions).sum()}")
    print(f"True Positive Rate: {100 * sensitivity:.2f}%")
    print(f"True Negative Rate: {100 * specificity:.2f}%")


if __name__ == "__main__":
    # Import train_test_split here to avoid requiring it for the functions above
    from sklearn.model_selection import train_test_split
    main()