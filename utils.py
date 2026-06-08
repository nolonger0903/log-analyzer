def calculate_similarity(text1: str, text2: str) -> float:
    """计算两个字符串的字符集合 Jaccard 相似度，返回 0~1 之间的浮点数"""
    set1 = set(text1)
    set2 = set(text2)
    intersection = set1 & set2
    union = set1 | set2
    if not union:
        return 0.0
    return len(intersection) / len(union)