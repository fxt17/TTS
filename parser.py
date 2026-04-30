import re

#文本解析
def parse_dialogue(text):
    lines = text.strip().split("\n")

    result = []

    pattern = re.compile(r"^(W|M|Narrator)\s*:\s*(.+)$")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        match = pattern.match(line)
        if match:
            speaker = match.group(1)
            content = match.group(2)

            result.append({
                "speaker": speaker,
                "text": content
            })

    return result