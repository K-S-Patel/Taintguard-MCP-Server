import re

EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
URL_PATTERN = r"https?://[^\s\"'<>]+"


def extract_tokens(value):
    """Pull out the things worth tracking: email addresses and URLs."""
    text = str(value)
    tokens = set(re.findall(EMAIL_PATTERN, text))
    tokens |= set(re.findall(URL_PATTERN, text))
    return {t.lower() for t in tokens}


def untrusted_args(args, user_prompt, untrusted_texts):
    """Return (argument name, value) pairs that came only from untrusted data."""
    prompt = user_prompt.lower()
    untrusted = [t.lower() for t in untrusted_texts]
    flagged = []
    for key, value in args.items():
        for token in extract_tokens(value):
            if token in prompt:
                continue                      # the user typed it, so it is trusted
            if any(token in text for text in untrusted):
                flagged.append((key, token))  # seen only in untrusted content
    return flagged