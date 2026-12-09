
def remove_empty_data(data, message_column, label_column):
    
    data = [
        row for row in data
        if row[message_column].strip()
        and row[label_column].strip()
    ]

    unique_data = []
    seen = set()

    for row in data:
        key = (row[message_column], row[label_column])

        if key not in seen:
            unique_data.append(row)
            seen.add(key)

    # Convert labels
    for row in unique_data:
        row[label_column] = int(row[label_column].strip())

    # Input and output
    X = [row[message_column].strip() for row in unique_data]
    y = [row[label_column] for row in unique_data]

    return X, y