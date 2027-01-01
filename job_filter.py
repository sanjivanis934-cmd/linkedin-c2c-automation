
C2C_KEYWORDS = [
    "C2C",
    "Corp to Corp",
    "Corp-to-Corp",
    "Corp to Corporation",
    "Corp-to-Corp"
]

EXCLUSION_KEYWORDS = [
    "no c2c",
    "not c2c",
    "no third party",
    "no third-party",
    "direct candidates only",
    "w2 only",
    "only w2",
    "no agencies",
    "no implementation partners"
]


def check_job_relevance(post_text):

    text = post_text.lower()

    # First check exclusion conditions
    for keyword in EXCLUSION_KEYWORDS:
        if keyword in text:
            return "Not Relevant"

    # Then check C2C conditions
    for keyword in C2C_KEYWORDS:
        if keyword.lower() in text:
            return "Relevant"

    return "Not Relevant"