from collections import Counter


def assert_exact_policy(actual, expected):
    actual_counts = Counter(actual)
    expected_counts = Counter(expected)

    missing = expected_counts - actual_counts
    unexpected = actual_counts - expected_counts

    assert not missing and not unexpected, (
        f"Security policy violation: "
        f"missing={dict(missing)}; "
        f"unexpected={dict(unexpected)}"
    )
