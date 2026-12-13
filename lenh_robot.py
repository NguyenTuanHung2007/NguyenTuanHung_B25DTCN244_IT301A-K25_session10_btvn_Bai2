"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""

import sys


_INVALID_MESSAGE = "Chuỗi lệnh không hợp lệ"
_COMMANDS = frozenset("LRUD")


def decode_v1(commands):
    """Giải nén trực tiếp bằng ngăn xếp; O(n + k) thời gian và O(n + k) bộ nhớ phụ."""
    if not isinstance(commands, str):
        raise ValueError(_INVALID_MESSAGE)

    stack = []
    parts = []
    index = 0

    while index < len(commands):
        char = commands[index]

        if char in _COMMANDS:
            parts.append(char)
            index += 1
            continue

        if char in "0123456789":
            number_start = index
            while index < len(commands) and commands[index] in "0123456789":
                index += 1
            if index == len(commands) or commands[index] != "[":
                raise ValueError(_INVALID_MESSAGE)

            count = int(commands[number_start:index])
            if count == 0:
                raise ValueError(_INVALID_MESSAGE)

            stack.append((count, parts))
            parts = []
            index += 1
            continue

        if char == "]":
            if not stack:
                raise ValueError(_INVALID_MESSAGE)

            count, outer_parts = stack.pop()
            block = "".join(parts)
            outer_parts.extend([block] * count)
            parts = outer_parts
            index += 1
            continue

        raise ValueError(_INVALID_MESSAGE)

    if stack:
        raise ValueError(_INVALID_MESSAGE)
    return "".join(parts)


def decode_v2(commands):
    """Biên dịch sang hậu tố rồi tính; O(n + k) thời gian và O(n + k) bộ nhớ phụ."""
    if not isinstance(commands, str):
        raise ValueError(_INVALID_MESSAGE)

    postfix = []
    open_counts = []
    index = 0

    while index < len(commands):
        char = commands[index]

        if char in _COMMANDS:
            postfix.append(char)
            index += 1
            continue

        if char in "0123456789":
            number_start = index
            while index < len(commands) and commands[index] in "0123456789":
                index += 1
            if index == len(commands) or commands[index] != "[":
                raise ValueError(_INVALID_MESSAGE)

            count = int(commands[number_start:index])
            if count == 0:
                raise ValueError(_INVALID_MESSAGE)

            postfix.append(("COUNT", count))
            open_counts.append(count)
            index += 1
            continue

        if char == "]":
            if not open_counts:
                raise ValueError(_INVALID_MESSAGE)

            open_counts.pop()
            postfix.append(("REPEAT",))
            index += 1
            continue

        raise ValueError(_INVALID_MESSAGE)

    if open_counts:
        raise ValueError(_INVALID_MESSAGE)

    values = []
    for token in postfix:
        if token in _COMMANDS:
            values.append(token)
        elif isinstance(token, tuple) and token[0] == "COUNT":
            values.append(token)
        else:
            marker_index = next(
                (
                    position
                    for position in range(len(values) - 1, -1, -1)
                    if isinstance(values[position], tuple)
                ),
                -1,
            )
            if marker_index == -1:
                raise ValueError(_INVALID_MESSAGE)

            count = values[marker_index][1]
            body = "".join(values[marker_index + 1:])
            del values[marker_index:]
            values.append(body * count)

    return "".join(values)


def route_message(commands):
    """Dùng giải pháp trực tiếp và in tối đa 12 bước; O(n + k) thời gian và bộ nhớ."""
    try:
        decoded = decode_v1(commands)
    except ValueError:
        return f"Từ chối: {_INVALID_MESSAGE}"

    step_count = len(decoded)
    if step_count <= 12:
        return f"{step_count} bước: {decoded}"
    return f"{step_count} bước: {decoded[:12]}..."


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
