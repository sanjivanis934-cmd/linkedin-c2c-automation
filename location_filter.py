import re

US_LOCATIONS = [
    "USA", "United States", "U.S.",
    "New York", "Dallas", "Texas",
    "California", "Florida", "Chicago",
    "New Jersey", "Seattle", "Boston",
    "Atlanta", "Houston", "Arizona",
    "North Carolina", "Virginia",
    "Illinois", "Indiana", "Georgia",
    "Phoenix", "Austin", "Buffalo",
    "Ohio", "Michigan", "Colorado",
    "Massachusetts", "Pennsylvania",
    "New Mexico", "Oregon", "Washington"
]

NON_US_LOCATIONS = [
    "India", "Pune", "Mumbai", "Nagpur",
    "Canada", "Toronto", "London, UK",
    "United Kingdom", "Australia"
]


def check_location(post_text):

    text = post_text.lower()

    has_usa = any(
        re.search(r"\b" + re.escape(location.lower()) + r"\b", text)
        for location in US_LOCATIONS
    )

    has_non_usa = any(
        re.search(r"\b" + re.escape(location.lower()) + r"\b", text)
        for location in NON_US_LOCATIONS
    )

    # Mixed locations need manual review
    if has_usa and has_non_usa:
        return "Review"

    if has_usa:
        return "USA"

    if has_non_usa:
        return "Non-USA"

    return "Review"