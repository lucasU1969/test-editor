def validate_brackets(input_ : str) -> tuple[int, bool, str]: 
    """
    Validates brackets in a given string.
    
    :param input_: string to validate
    :type input_: str
    :return: tuple that containing de index of the error (or -1 if there is none), True of False whether the str in valid or not, and the error message.
    :rtype: tuple[int, bool, str]
    """
    # , '\'': '\'', '"': '"'
    matches = {'(': ')', '[': ']', '{': '}'}
    inv_matches = {')': '(', ']': '[', '}':'{'}

    in_str = False
    str_start = 0
    in_comment = False

    stack = list()
    for idx, char in enumerate(input_):
        char_in_matches = char in matches
        if char == "#": 
            in_comment = True
        elif char == "\n" and in_comment:
            in_comment = False
        elif (char == "'" or char == '"') and (not in_comment) and (not in_str):
            in_str = str(char)
            str_start = int(idx)
        elif char == in_str: 
            in_str = False
        elif char == "\n" and in_str:
            return idx, False, f"Invalid Syntax: Enter in a string {in_str}"
        if char_in_matches and not in_comment and not in_str:
            stack.append((idx, char))
        elif stack and matches.get(stack[-1][1]) == char:
            stack.pop()
        elif (char in inv_matches) and (not in_comment) and (not in_str): 
            return idx, False, f"Invalid Syntax: Missing {inv_matches[char]}"
    if stack:
        return stack[-1][0], False, f"Invalid Syntax: Missing {matches[stack[-1][1]]}"
    if in_str:
        return str_start, False, f"Invalid Syntax: String {in_str} not closed"
    return -1, True, "Valid Syntax"

if __name__ == "__main__": 
    while True:
        input_ = input("ingrese la cadena a validar (para salir ingrese 0): \n")
        if input_ == '0':
            break
        print(validate_brackets(input_))