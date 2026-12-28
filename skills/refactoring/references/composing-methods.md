# Composing Methods

Refactoring techniques for structuring and clarifying functions and methods. Code examples use Python to illustrate language-agnostic refactoring mechanics; adapt idioms and type checks to the target language.

## Table of Contents

- [Extract Function](#extract-function)
- [Inline Function](#inline-function)
- [Extract Variable](#extract-variable)
- [Inline Variable](#inline-variable)
- [Replace Temp with Query](#replace-temp-with-query)
- [Split Variable](#split-variable)
- [Remove Assignments to Parameters](#remove-assignments-to-parameters)

---

## Extract Function

Move a cohesive block of code into a new function with an intention-revealing name.

### Motivation

- Express code intent through the function name
- Reduce duplication
- Keep functions small and focused

### Before

```python
def print_owing(invoice):
    print_banner()
    outstanding = calculate_outstanding(invoice)

    # print details
    print(f"name: {invoice.customer}")
    print(f"amount: {outstanding}")
```

### After

```python
def print_owing(invoice):
    print_banner()
    outstanding = calculate_outstanding(invoice)
    print_details(invoice, outstanding)

def print_details(invoice, outstanding):
    print(f"name: {invoice.customer}")
    print(f"amount: {outstanding}")
```

### Steps

1. Create a new function named after what the block accomplishes
2. Copy the extracted code into the new function
3. Pass any required local variables as parameters
4. Replace the original block with a call to the new function
5. Run tests and configured checks

---

## Inline Function

Replace calls to a trivial function with its body and remove the function (after verifying external/public references).

### Motivation

- The body is already as clear as the function name
- Remove unnecessary indirection
- Simplify code before a larger restructuring step

### Before

```python
def get_rating(driver):
    return 2 if more_than_five_late_deliveries(driver) else 1

def more_than_five_late_deliveries(driver):
    return driver.late_deliveries > 5
```

### After

```python
def get_rating(driver):
    return 2 if driver.late_deliveries > 5 else 1
```

---

## Extract Variable

Assign parts of a complex expression to well-named local variables.

### Motivation

- Make each term of an expression self-explanatory
- Simplify debugging by making intermediate values inspectable

### Before

```python
def price(order):
    return (
        order.quantity * order.item_price
        - max(0, order.quantity - 500) * order.item_price * 0.05
        + min(order.quantity * order.item_price * 0.1, 100)
    )
```

### After

```python
def price(order):
    base_price = order.quantity * order.item_price
    quantity_discount = max(0, order.quantity - 500) * order.item_price * 0.05
    shipping = min(base_price * 0.1, 100)
    return base_price - quantity_discount + shipping
```

---

## Inline Variable

Replace a temporary variable with the expression it holds when the name adds no clarity.

### Motivation

- The variable name adds no more meaning than the expression itself
- The variable gets in the way of further refactoring

### Before

```python
def is_large_order(order):
    base_price = order.base_price
    return base_price > 1000
```

### After

```python
def is_large_order(order):
    return order.base_price > 1000
```

---

## Replace Temp with Query

Replace a temporary variable storing a calculation with a reusable function call.

### Motivation

- Make calculation logic reusable across functions or methods
- Prepare a long function to be split without passing extra temporary variables

### Before

```python
def calculate_total(order):
    base_price = order.quantity * order.unit_price
    if base_price > 1000:
        return base_price * 0.95
    else:
        return base_price * 0.98
```

### After

```python
def calculate_total(order):
    if base_price(order) > 1000:
        return base_price(order) * 0.95
    else:
        return base_price(order) * 0.98

def base_price(order):
    return order.quantity * order.unit_price
```

---

## Split Variable

Give each distinct responsibility its own variable instead of reusing one variable for multiple meanings.

### Motivation

- Prevent readers from confusing different values stored under the same name
- Reduce bugs caused by updating or reusing a variable intended for an earlier calculation

### Before

```python
def print_rectangle_metrics(height, width):
    temp = 2 * (height + width)
    print(temp)
    temp = height * width
    print(temp)
```

### After

```python
def print_rectangle_metrics(height, width):
    perimeter = 2 * (height + width)
    print(perimeter)
    area = height * width
    print(area)
```

---

## Remove Assignments to Parameters

Copy a parameter into a local variable before modifying it inside the function body.

### Motivation

- Keep the original argument value unambiguous throughout the function
- Avoid confusion between mutating an argument binding and changing the caller's object

### Before

```python
def discount(input_val, quantity):
    if input_val > 50:
        input_val -= 2
    if quantity > 100:
        input_val -= 1
    return input_val
```

### After

```python
def discount(input_val, quantity):
    result = input_val
    if input_val > 50:
        result -= 2
    if quantity > 100:
        result -= 1
    return result
```
