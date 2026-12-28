# Simplifying Conditionals

Refactoring techniques for untangling and clarifying conditional logic. Code examples use Python to illustrate language-agnostic refactoring mechanics; adapt idioms and type checks to the target language.

## Table of Contents

- [Decompose Conditional](#decompose-conditional)
- [Consolidate Conditional Expression](#consolidate-conditional-expression)
- [Replace Nested Conditional with Guard Clauses](#replace-nested-conditional-with-guard-clauses)
- [Replace Conditional with Lookup Table](#replace-conditional-with-lookup-table)
- [Replace Conditional with Polymorphism](#replace-conditional-with-polymorphism)
- [Introduce Special Case](#introduce-special-case)
- [When to Apply](#when-to-apply)

---

## Decompose Conditional

Extract the condition and each branch of a complex conditional into well-named methods or functions.

### Motivation

- Make the intent of the condition immediately readable
- Allow each branch calculation to be understood independently

### Before

```python
class Billing:
    def __init__(self, summer_start, summer_end, summer_rate, winter_rate, winter_service_charge):
        self.summer_start = summer_start
        self.summer_end = summer_end
        self.summer_rate = summer_rate
        self.winter_rate = winter_rate
        self.winter_service_charge = winter_service_charge

    def calculate_charge(self, date, quantity):
        if date < self.summer_start or date > self.summer_end:
            charge = quantity * self.winter_rate + self.winter_service_charge
        else:
            charge = quantity * self.summer_rate
        return charge
```

### After

```python
class Billing:
    def __init__(self, summer_start, summer_end, summer_rate, winter_rate, winter_service_charge):
        self.summer_start = summer_start
        self.summer_end = summer_end
        self.summer_rate = summer_rate
        self.winter_rate = winter_rate
        self.winter_service_charge = winter_service_charge

    def calculate_charge(self, date, quantity):
        if self.is_summer(date):
            return self.summer_charge(quantity)
        return self.winter_charge(quantity)

    def is_summer(self, date):
        return self.summer_start <= date <= self.summer_end

    def summer_charge(self, quantity):
        return quantity * self.summer_rate

    def winter_charge(self, quantity):
        return quantity * self.winter_rate + self.winter_service_charge
```

---

## Consolidate Conditional Expression

Combine separate checks that share the exact same outcome into one named predicate.

### Motivation

- Make it clear that multiple conditions represent a single conceptual rule
- Prepare the consolidated predicate for extraction and reuse

### Before

```python
def disability_amount(employee):
    if employee.seniority < 2:
        return 0
    if employee.months_disabled > 12:
        return 0
    if employee.is_part_time:
        return 0
    return employee.base_disability_amount()
```

### After

```python
def disability_amount(employee):
    if is_not_eligible_for_disability(employee):
        return 0
    return employee.base_disability_amount()

def is_not_eligible_for_disability(employee):
    return (
        employee.seniority < 2
        or employee.months_disabled > 12
        or employee.is_part_time
    )
```

---

## Replace Nested Conditional with Guard Clauses

Return early for special or boundary cases so the main path stays flat.

### Motivation

- Reduce nesting and cognitive load
- Separate edge cases from the normal flow

### Before

```python
def get_payment_amount(employee):
    if employee.is_separated:
        result = separated_amount()
    else:
        if employee.is_retired:
            result = retired_amount()
        else:
            result = normal_pay_amount()
    return result
```

### After

```python
def get_payment_amount(employee):
    if employee.is_separated:
        return separated_amount()
    if employee.is_retired:
        return retired_amount()
    return normal_pay_amount()
```

---

## Replace Conditional with Lookup Table

Replace branching that only selects a simple value or handler by key with a dictionary or map lookup.

### Motivation

- Differences between branches are small and uniform
- Adding a new case requires one table entry instead of editing control flow
- Avoids unnecessary class hierarchy overhead when polymorphism is overkill

### Before

```python
def category_multiplier(category):
    if category == "book":
        return 0.9
    elif category == "food":
        return 1
    elif category == "electronics":
        return 1.08
    return 1
```

### After

```python
CATEGORY_MULTIPLIERS = {
    "book": 0.9,
    "food": 1,
    "electronics": 1.08,
}

def category_multiplier(category):
    return CATEGORY_MULTIPLIERS.get(category, 1)
```

### Steps

1. Move each branch's key and return value into a table/dictionary
2. Preserve the original default/else fallback value
3. Verify known cases, unknown keys, and empty inputs with tests

---

## Replace Conditional with Polymorphism

Replace repeated type-based branching with subclass methods dispatched polymorphically, preserving unknown-type fallback behavior.

### Motivation

- Type-based branching appears across multiple places
- Adding a new type becomes localized to a new subclass
- Supports the Open/Closed Principle without forcing changes across callers

### Before

```python
class Bird:
    def __init__(self, bird_type, number_of_coconuts=0, voltage=0, is_nailed=False):
        self.type = bird_type
        self.number_of_coconuts = number_of_coconuts
        self.voltage = voltage
        self.is_nailed = is_nailed

    def get_speed(self):
        if self.type == "european":
            return 35
        elif self.type == "african":
            return 40 - 2 * self.number_of_coconuts
        elif self.type == "norwegian_blue":
            return 0 if self.is_nailed else 10 + self.voltage / 10
        return None
```

### After

```python
from abc import ABC, abstractmethod

class Bird(ABC):
    @abstractmethod
    def get_speed(self):
        pass

class EuropeanSwallow(Bird):
    def get_speed(self):
        return 35

class AfricanSwallow(Bird):
    def __init__(self, number_of_coconuts=0):
        self.number_of_coconuts = number_of_coconuts

    def get_speed(self):
        return 40 - 2 * self.number_of_coconuts

class NorwegianBlueParrot(Bird):
    def __init__(self, voltage=0, is_nailed=False):
        self.voltage = voltage
        self.is_nailed = is_nailed

    def get_speed(self):
        return 0 if self.is_nailed else 10 + self.voltage / 10

class UnknownBird(Bird):
    def get_speed(self):
        return None

def create_bird(bird_type, number_of_coconuts=0, voltage=0, is_nailed=False):
    if bird_type == "european":
        return EuropeanSwallow()
    if bird_type == "african":
        return AfricanSwallow(number_of_coconuts)
    if bird_type == "norwegian_blue":
        return NorwegianBlueParrot(voltage, is_nailed)
    return UnknownBird()
```

### Steps

1. Create a subclass for each case in the conditional (including a fallback class if unknown types are handled)
2. Move each branch's logic into the matching subclass method
3. Add a factory function returning the appropriate subclass instance
4. Replace callers' conditional branches with polymorphic calls

---

## Introduce Special Case

Replace repeated `None`/missing-value checks with a dedicated special-case object providing default behavior.

### Motivation

- Eliminate duplicated null/special-value checks across callers
- Keep default behavior for missing objects defined in one place

### Before

```python
class Site:
    def __init__(self, customer=None):
        self._customer = customer

    @property
    def customer(self):
        return self._customer

# Callers check explicitly for None
customer_name = "occupant" if site.customer is None else site.customer.name
billing_plan = BillingPlan.basic() if site.customer is None else site.customer.billing_plan
```

### After

```python
class UnknownCustomer:
    @property
    def name(self):
        return "occupant"

    @property
    def billing_plan(self):
        return BillingPlan.basic()

class Site:
    def __init__(self, customer=None):
        self._customer = customer

    @property
    def customer(self):
        return UnknownCustomer() if self._customer is None else self._customer

# Callers no longer duplicate None checks
customer_name = site.customer.name
billing_plan = site.customer.billing_plan
```

---

## When to Apply

| Situation | Pattern |
| --- | --- |
| Condition and branch intent are unclear | Decompose Conditional |
| Multiple conditions lead to the same result | Consolidate Conditional Expression |
| Deeply nested conditionals obscure the main path | Replace Nested Conditional with Guard Clauses |
| Branches simply map keys to values or handlers | Replace Conditional with Lookup Table |
| Type-based branching is duplicated across multiple sites | Replace Conditional with Polymorphism |
| `None` or special-value checks are repeated across callers | Introduce Special Case |
