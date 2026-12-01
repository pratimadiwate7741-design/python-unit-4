"""Console input and formatting helpers."""

from math import isfinite

from exceptions import ValidationError


def parse_number(value, label, minimum=None, maximum=None):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError("{} must be numeric.".format(label))
    if not isfinite(number):
        raise ValidationError("{} must be a finite number.".format(label))
    if minimum is not None and number < minimum:
        raise ValidationError("{} must be at least {}.".format(label, minimum))
    if maximum is not None and number > maximum:
        raise ValidationError("{} must be at most {}.".format(label, maximum))
    return number


def parse_integer(value, label, minimum=None, maximum=None):
    text = str(value).strip()
    try:
        number = int(text)
    except (TypeError, ValueError):
        raise ValidationError("{} must be a whole number.".format(label))
    if minimum is not None and number < minimum:
        raise ValidationError("{} must be at least {}.".format(label, minimum))
    if maximum is not None and number > maximum:
        raise ValidationError("{} must be at most {}.".format(label, maximum))
    return number


def prompt_required(prompt, input_fn=input):
    value = input_fn(prompt).strip()
    if not value:
        raise ValidationError("This field cannot be empty.")
    return value


def print_table(headers, rows):
    """Print simple aligned text columns without external dependencies."""
    data = [[str(value) for value in row] for row in rows]
    widths = [
        max([len(str(header))] + [len(row[index]) for row in data])
        for index, header in enumerate(headers)
    ]
    line = " | ".join(str(header).ljust(widths[i]) for i, header in enumerate(headers))
    print(line)
    print("-+-".join("-" * width for width in widths))
    for row in data:
        print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)))
