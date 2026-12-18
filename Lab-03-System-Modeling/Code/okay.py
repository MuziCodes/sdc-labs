def parse_markdown_headers(text):
    result = []
    i = 0
    text_length = len(text)

    while i < text_length:
        if text[i] != '#':
            result.append(text[i])
            i += 1
            continue
        start_hash = i
        while i < text_length and text[i] == '#':
            i += 1
        level = i - start_hash
        if level not in (1, 2) or i == text_length or text[i] != ' ':
            result.append(text[start_hash:i])
            continue
        while i < text_length and text[i] == ' ':
            i += 1
        start_text = i
        while i < text_length and text[i] != '\n':
            i += 1
        header_text = text[start_text:i]
        if header_text and header_text[-1] == '\r':
            header_text = header_text[:-1]
        symbol = '=' if level == 1 else '-'
        formatted = header_text.upper() if level == 1 else header_text
        result.append(formatted + '\n' + symbol * len(header_text))

    return ''.join(result)
test1 = "# Main Title\nContent here\n## Subsection"
test2 = "Text before\n# Header in middle\nText after"
test3 = "### This should remain unchanged"
test4 = "#### Also unchanged\n# But this gets formatted"

print(parse_markdown_headers(test1))
print(parse_markdown_headers(test2))
print(parse_markdown_headers(test3))
print(parse_markdown_headers(test4))
