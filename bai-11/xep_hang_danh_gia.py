"""Xếp hạng sản phẩm theo điểm đánh giá trung bình trên Lazada."""


def is_valid_counts(counts):
    """Có sẵn. Hợp lệ khi là list đúng 5 số nguyên không âm (số lượt 1 sao đến 5 sao)."""
    return isinstance(counts, list) and len(counts) == 5 and all(isinstance(c, int) and c >= 0 for c in counts)


def summary(counts):
    """Trả về (tổng số sao, số lượt đánh giá) từ 5 số đếm."""
    total_stars = sum((star + 1) * count for star, count in enumerate(counts))
    total_reviews = sum(counts)
    return total_stars, total_reviews


def _comes_before(first, second):
    """Trả về True nếu sản phẩm first đứng trước second.

    Mỗi phần tử có dạng (mã, tổng_sao, số_lượt) với số_lượt > 0.
    So điểm trung bình s1/t1 > s2/t2 bằng tích chéo s1 * t2 > s2 * t1 để tránh
    sai số dấu phẩy động và không dùng phép chia.
    """
    code_a, stars_a, reviews_a = first
    code_b, stars_b, reviews_b = second

    left = stars_a * reviews_b
    right = stars_b * reviews_a
    if left != right:
        return left > right
    if reviews_a != reviews_b:
        return reviews_a > reviews_b
    return code_a < code_b


def _insertion_sort(items, comes_before):
    """Sắp xếp chèn tại chỗ theo hàm so sánh comes_before."""
    for i in range(1, len(items)):
        current = items[i]
        j = i - 1
        while j >= 0 and comes_before(current, items[j]):
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = current


def rank_products(products):
    """Các dòng xếp hạng: sản phẩm có đánh giá, rồi sản phẩm chưa có đánh giá, rồi dòng bỏ qua."""
    rated = []
    unrated = []
    invalid = []

    for code, counts in products:
        if not is_valid_counts(counts):
            invalid.append(code)
            continue
        total_stars, total_reviews = summary(counts)
        if total_reviews == 0:
            unrated.append(code)
        else:
            rated.append((code, total_stars, total_reviews))

    _insertion_sort(rated, _comes_before)
    _insertion_sort(unrated, lambda a, b: a < b)

    lines = []
    for rank, (code, total_stars, total_reviews) in enumerate(rated, start=1):
        avg = total_stars / total_reviews
        lines.append(f"{rank}. {code} | {avg:.2f} sao | {total_reviews} đánh giá")
    for code in unrated:
        lines.append(f"- {code} | chưa có đánh giá")
    for code in invalid:
        lines.append(f"Bỏ qua {code}: số đánh giá không hợp lệ")
    return lines


if __name__ == "__main__":
    products = [("SP201", [0, 0, 1, 3, 9]), ("SP202", [0, 0, 0, 1, 1]), ("SP203", [0, 0, 1, 1, 4]),
                ("SP204", [0, 0, 0, 2, 2]), ("SP209", [0, 0, 0, 0, 0]), ("SP205", [0, 0, 0, 1, 2]),
                ("SP210", [1, 2, -1, 0, 3]), ("SP206", [2, 0, 0, 0, 0]), ("SP207", [0, 0, 0, 0, 0])]
    for line in rank_products(products):
        print(line)
