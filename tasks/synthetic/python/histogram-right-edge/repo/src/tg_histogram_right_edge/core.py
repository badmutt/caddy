def histogram(values, edges):
    counts = [0] * (len(edges)-1)
    for value in values:
        for i in range(len(edges)-1):
            if edges[i] <= value < edges[i+1]:
                counts[i] += 1; break
    return counts
