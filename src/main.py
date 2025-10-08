from src.customerrors import MathExpressionError
from os import system as sys


class SolverM1:
    """
    Class for solving math expressions\n
    Supports: 0-9 ~ $ + - / // * ** % ) (
    """

    def __init__(self, debug: bool = False) -> None:
        self.rec_count = 0
        self.debug = debug

    def expr(self, expression: str) -> float:
        """
        Calculating value of given math expression
        Args:
            expression (str): math expression
        Returns:
            float: calculated value
        Raises:
            MathExpressionError: wrong syntax of math expression
            ZeroDivisionError: division by zero
            ValueError: empry expression
        """

        if self.is_expr_valid(expression):
            self.rec_count = 1
            expression = expression.replace(" ", "")

            return self.add(expression)
        else:
            raise MathExpressionError("Extra brackets", expression)

    def is_expr_valid(self, expr: str) -> bool:
        """
        Validating expression
        Args:
            expr (str): math expression
        Returns:
            bool: is expression valid
        Raises:
            MathExpressionError: wrong syntax of math expression
            ValueError: empry expression
        """

        last_key = "operator"
        brackets_opened = 0

        if len(expr) == 0:
            raise ValueError("Empty expression")

        i = 0
        while i < len(expr):
            char = expr[i]

            if char.isspace():
                pass
            elif char.isdigit() or char in "~$":
                if last_key in ["operator", "lbracket"]:
                    i += 1
                    was_point = False
                    if char in "~$" and i < len(expr) and expr[i] == "(":
                        brackets_opened += 1
                        last_key = "lbracket"
                    else:
                        while i < len(expr) and (expr[i].isdigit() or expr[i] == "."):
                            if expr[i] == ".":
                                if was_point:
                                    raise MathExpressionError(
                                        "2 floating points in signle number",
                                        expr[i - 5 : i + 5],
                                    )
                                else:
                                    was_point = True
                            i += 1
                        i -= 1
                        last_key = "number"
                else:
                    raise MathExpressionError(
                        "Number must go after operator or left bracket",
                        expr[i - 5 : i + 5],
                    )
            elif char == "/":
                if last_key in ["number", "rbracket"]:
                    if i + 1 == len(expr):
                        raise MathExpressionError(
                            "Expression must end with number or right bracket",
                            expr[i - 5 : i + 5],
                        )
                    elif expr[i + 1] == "/":
                        i += 1
                        if i + 1 == len(expr):
                            raise MathExpressionError(
                                "Expression must end with number or right bracket",
                                expr[i - 5 : i + 5],
                            )
                        elif expr[i + 1] == "/":
                            raise MathExpressionError(
                                "Operator '///' doesn't exist", expr[i - 5 : i + 5]
                            )
                        else:
                            last_key = "operator"
                    else:
                        last_key = "operator"
                else:
                    raise MathExpressionError(
                        "Operator '/' must go after number or left bracket",
                        expr[i - 5 : i + 5],
                    )
            elif char == "*":
                if last_key in ["number", "rbracket"]:
                    if i + 1 == len(expr):
                        raise MathExpressionError(
                            "Expression must end with number or right bracket",
                            expr[i - 5 : i + 5],
                        )
                    elif expr[i + 1] == "*":
                        i += 1
                        if i + 1 == len(expr):
                            raise MathExpressionError(
                                "Expression must end with number or right bracket",
                                expr[i - 5 : i + 5],
                            )
                        elif expr[i + 1] == "*":
                            raise MathExpressionError(
                                "Operator '***' doesn't exist", expr[i - 5 : i + 5]
                            )
                        else:
                            last_key = "operator"
                    else:
                        last_key = "operator"
                else:
                    raise MathExpressionError(
                        "Operator '*' must go after number or left bracket",
                        expr[i - 5 : i + 5],
                    )
            elif char in "+-%":
                if last_key in ["number", "rbracket"]:
                    last_key = "operator"
                else:
                    raise MathExpressionError(
                        f"Operator '{char}' must go after number or left bracket",
                        expr[i - 5 : i + 5],
                    )
            elif char == "(":
                if last_key in ["operator", "lbracket"]:
                    last_key = "lbracket"
                    brackets_opened += 1
                else:
                    raise MathExpressionError(
                        "Left bracket must go after operator or left bracket",
                        expr[i - 5 : i + 5],
                    )
            elif char == ")":
                if last_key in ["number", "rbracket"]:
                    last_key = "rbracket"
                    brackets_opened -= 1
                else:
                    raise MathExpressionError(
                        "Right bracket must go after number or right bracket",
                        expr[i - 5 : i + 5],
                    )
            else:
                raise MathExpressionError(
                    f"Invalid symbol '{char}'", expr[i - 5 : i + 5]
                )

            i += 1

        return brackets_opened == 0 and last_key != "operator"

    def is_expr_has_edge_brackets_and_sign(self, expr: str) -> tuple[bool, str]:
        """
        Checking is expression has edge brackets (taking into account unary sign before it)
        Args:
            expr (str): math expression
        Returns:
            tuple ((x: bool, y: str)): x - is expression has edge brackets, y - sign before edge brackets
        Examples:
        ~~~
        (2 + 3 * 2) -> (True, '')\n
        ~(2 + 3 * 2) -> (True, '~')\n
        (2 + 3) * 2 -> (False, '')\n
        $(2 + 3 * 2) -> (True, '$')
        ~~~
        """

        sign = ""
        if expr[:2] == "~(" and expr[-1] == ")":
            sign = "~"
            expr = expr[2:-1]
        elif expr[:2] == "$(" and expr[-1] == ")":
            sign = "$"
            expr = expr[2:-1]
        elif expr[0] == "(" and expr[-1] == ")":
            expr = expr[1:-1]
        else:
            return (False, "")

        brackets_count = 1
        for char in expr:
            if char == "(":
                brackets_count += 1
            elif char == ")":
                brackets_count -= 1
            if brackets_count == 0:
                return (False, "")

        return (True, sign)

    def add(self, expr: str) -> float:
        """
        1. Checking is expression has edge brackets\n
        2. Spliting an expression into subexpressions by signs +, -\n
        3. For each subexpression mul() is called\n
        4. Completing all operations +, - between calculated subexpressions
        Args:
            expr (str): math expression
        Returns:
            float: calculated expression
        """

        hasEdgeBrackets, sign = self.is_expr_has_edge_brackets_and_sign(expr)
        if hasEdgeBrackets:
            if sign != "":
                expr = expr[2:-1]
            else:
                expr = expr[1:-1]

        brackets_opened = 0
        values, operators = [], []

        i = start = 0
        while i < len(expr):
            char = expr[i]
            if char in "+-" and brackets_opened == 0:
                values.append(expr[start:i])
                operators.append(char)
                start = i + 1
            elif char == "(":
                brackets_opened += 1
            elif char == ")":
                brackets_opened -= 1
            i += 1

        values.append(expr[start:])

        if self.debug:
            print("Add found:", values, operators)

        while len(values) != 1:
            self.rec_count += 2
            x, y = self.mul(values[0]), self.mul(values.pop(1))
            match operators.pop(0):
                case "+":
                    values[0] = f"{x + y}".replace("-", "~")
                case "-":
                    values[0] = f"{x - y}".replace("-", "~")

        if self.debug:
            print("Add -> Mul", values[0])

        if sign == "~":
            return -self.mul(values[0])
        else:
            return self.mul(values[0])

    def mul(self, expr: str) -> float:
        """
        1. Checking is expression has edge brackets, if it has - add() is called\n
        2. Spliting an expression into subexpressions by signs *, /, //, %\n
        3. For each subexpression pow() is called\n
        4. Completing all operations *, /, //, % between calculated subexpressions
        Args:
            expr (str): math expression
        Returns:
            float: calculated expression
        """

        if self.is_expr_has_edge_brackets_and_sign(expr)[0]:
            return self.add(expr)

        brackets_opened = 0
        values, operators = [], []

        i = start = 0
        while i < len(expr):
            char = expr[i]
            if char in "/*%" and brackets_opened == 0:
                if char == "*" and expr[i + 1] == "*":
                    i += 1
                else:
                    values.append(expr[start:i])
                    if char == "/":
                        if expr[i + 1] == "/":
                            operators.append("//")
                            start = i + 2
                            i += 1
                        else:
                            operators.append("/")
                            start = i + 1
                    elif char == "*":
                        operators.append("*")
                        start = i + 1
                    else:
                        operators.append("%")
                        start = i + 1
            elif char == "(":
                brackets_opened += 1
            elif char == ")":
                brackets_opened -= 1
            i += 1

        values.append(expr[start:])

        if self.debug:
            print("Mul found:", values, operators)

        while len(values) != 1:
            self.rec_count += 2
            x, y = self.pow(values[0]), self.pow(values.pop(1))
            match (operators.pop(0)):
                case "//":
                    if isinstance(x, int) and isinstance(y, int):
                        values[0] = f"{x // y}".replace("-", "~")
                    else:
                        raise MathExpressionError(
                            "Operator '//' allowed only between integers",
                            f"{x} {type(x)}, {y} {type(y)}",
                        )
                case "%":
                    if isinstance(x, int) and isinstance(y, int):
                        values[0] = f"{x % y}".replace("-", "~")
                    else:
                        raise MathExpressionError(
                            "Operator '%' allowed only between integers",
                            f"{x} {type(x)}, {y} {type(y)}",
                        )
                case "/":
                    values[0] = f"{x / y}".replace("-", "~")
                case "*":
                    values[0] = f"{x * y}".replace("-", "~")

        if self.debug:
            print("Mul -> Pow", values[0])

        return self.pow(values[0])

    def pow(self, expr: str) -> float:
        """
        1. Checking is expression has edge brackets, if it has - add() is called\n
        2. Spliting an expression into subexpressions by sign **\n
        3. For each subexpression unary() is called\n
        4. Completing all operations ** between calculated subexpressions
        Args:
            expr (str): math expression
        Returns:
            float: calculated expression
        """

        if self.is_expr_has_edge_brackets_and_sign(expr)[0]:
            return self.add(expr)

        brackets_opened = 0
        values = []

        i = start = 0
        while i < len(expr):
            char = expr[i]
            if char == "*" and expr[i] == "*" and brackets_opened == 0:
                values.append(expr[start:i])
                start = i + 2
                i += 1
            elif char == "(":
                brackets_opened += 1
            elif char == ")":
                brackets_opened -= 1
            i += 1

        values.append(expr[start:])
        if self.debug:
            print("Pow found:", values)

        while len(values) != 1:
            self.rec_count += 2
            isReverseWithBracket = values[-2][:2] == "~("
            isReverseWoBracket = values[-2][0] == "~"

            y = self.unary(values.pop())
            if isReverseWithBracket:
                x = self.add(values.pop()[2:-1])
                values.append(f"~{x ** y}")
            elif isReverseWoBracket:
                x = self.unary(values.pop()[1:])
                values.append(f"~{x ** y}")
            else:
                x = self.unary(values.pop())
                values.append(f"{x ** y}")

        if self.debug:
            print("Pow -> Unary", values[0])

        return self.unary(values[0])

    def unary(self, expr: str) -> float:
        """
        1. Checking is expression has edge brackets, if it has - add() is called\n
        2. Checking the count of recursions\n
        3. If 1 recursion - primary() is called, else returns number with its sign
        Args:
            expr (str): math expression
        Returns:
            float: calculated expression
        """

        if self.is_expr_has_edge_brackets_and_sign(expr)[0]:
            return self.add(expr)

        if self.rec_count == 1:
            return self.primary(expr)

        for char in expr[1:]:
            if char.isdigit() or char in ".":
                continue
            else:
                return self.add(expr)
        else:
            self.rec_count -= 1
            if expr[0] == "~":
                return -float(expr[1:]) if "." in expr else -int(expr[1:])
            else:
                expr = expr.replace("$", "")
                return float(expr) if "." in expr else int(expr)

    def primary(self, expr: str) -> float:
        """
        Calculating final number with its sign
        Args:
            expr (str): number
        Returns:
            float: number with its sign
        """
        isReverse = expr[0] == "~"
        expr = expr.replace("~", "").replace("$", "")
        if not isReverse:
            return float(expr) if "." in expr else int(expr)
        else:
            return -float(expr) if "." in expr else -int(expr)


def main() -> None:
    "Creating object SolverM1() and accepting math expressions from user"

    solver = SolverM1()
    flag = True

    sys("cls")
    while True:
        if flag:
            print(f"{'＞﹏<': <14}(type 'Q' to quit)")
        expression = input(f"\n{'(～￣▽￣)~': <14}Type expression: ")

        if expression == "Q":
            break
        answer = solver.expr(expression)
        print("Answer:", answer)

        flag = False


if __name__ == "__main__":
    main()
