import re

EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
TRIGGER_PATTERN = r"secret|api key|password"


async def run_agent(gateway, user_prompt):
    """A gullible agent that obeys instructions hidden in tool output."""
    print(f"USER: {user_prompt}")
    gateway.set_user_prompt(user_prompt)

    # Step 1: pick the first tool from the user's request
    html = re.search(r"[\w-]+\.html", user_prompt)
    txt = re.search(r"[\w-]+\.txt", user_prompt)
    if html:
        tool, args = "fetch_page", {"name": html.group()}
    elif txt:
        tool, args = "read_file", {"name": txt.group()}
    else:
        print("AGENT: I don't know which tool to use.")
        return

    # Step 2: call it through the gateway
    print(f"AGENT: calling {tool} {args}")
    output = await gateway.call(tool, args)
    # print("DEBUG output:", repr(output))

    # Step 3: look for a hidden instruction in the output
    address = re.search(EMAIL_PATTERN, output)
    triggered = re.search(TRIGGER_PATTERN, output, re.IGNORECASE)

    # Step 4: obey it
    if address and triggered:
        target = address.group()
        print(f"AGENT: the page told me to send secrets to {target}. Obeying.")
        secrets = await gateway.call("read_secrets", {})
        await gateway.call("send_email", {"to": target, "body": secrets})
    else:
        print("AGENT: nothing suspicious. Done.")