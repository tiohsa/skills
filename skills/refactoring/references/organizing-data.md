# Organizing Data

Refactoring techniques for improving data structures and encapsulation. Code examples use Python to illustrate language-agnostic refactoring mechanics; adapt idioms and type checks to the target language.

## Table of Contents

- [Replace Primitive with Object](#replace-primitive-with-object)
- [Replace Type Code with Subclasses](#replace-type-code-with-subclasses)
- [Change Value to Reference](#change-value-to-reference)
- [Encapsulate Collection](#encapsulate-collection)
- [Rename Field](#rename-field)
- [Replace Derived Variable with Query](#replace-derived-variable-with-query)

---

## Replace Primitive with Object

Wrap a primitive value that carries domain validation, ordering, or formatting rules in a small dedicated class.

### Motivation

- Attach domain behavior directly to the concept
- Centralize validation and comparison logic in one place

### Before

```python
class Order:
    def __init__(self, priority="normal"):
        self.priority = priority  # "low", "normal", "high", "rush"

# Caller counts orders with priority "high" or "rush"
high_priority_count = len(
    [o for o in orders if o.priority == "high" or o.priority == "rush"]
)
```

### After

```python
class Priority:
    LEVELS = ["low", "normal", "high", "rush"]

    def __init__(self, value):
        if value not in self.LEVELS:
            raise ValueError(f"Invalid priority: {value}")
        self._value = value

    def _index(self):
        return self.LEVELS.index(self._value)

    def higher_than(self, other):
        return self._index() > other._index()

    def at_least(self, other):
        return self._index() >= other._index()

    def __eq__(self, other):
        if isinstance(other, Priority):
            return self._value == other._value
        return NotImplemented

    def __str__(self):
        return self._value

class Order:
    def __init__(self, priority="normal"):
        self.priority = priority

    @property
    def priority(self):
        return self._priority

    @priority.setter
    def priority(self, value):
        self._priority = value if isinstance(value, Priority) else Priority(value)

# Caller uses at_least(Priority("high")) to preserve the "high" or "rush" condition
high = Priority("high")
high_priority_count = len([o for o in orders if o.priority.at_least(high)])
```

> Note: Using `higher_than(Priority("high"))` instead of `at_least(Priority("high"))` would silently exclude `"high"` orders and change behavior. Keeping the setter accepting either `Priority` or a valid priority string preserves mutability while migrating callers.

---

## Replace Type Code with Subclasses

Replace a type code that drives conditional behavior across methods with subclasses.

### Motivation

- Behavior varies cleanly by type
- Polymorphism eliminates repeated type-code branching

### Before

```python
class Employee:
    def __init__(self, name, type_code, salary=0, sales=0):
        self.name = name
        self.type = type_code  # "engineer", "salesman", "manager"
        self.salary = salary
        self.sales = sales

    def calculate_bonus(self):
        if self.type == "engineer":
            return self.salary * 0.1
        elif self.type == "salesman":
            return self.salary * 0.2 + self.sales * 0.05
        elif self.type == "manager":
            return self.salary * 0.3
        raise ValueError(f"Unknown employee type: {self.type}")
```

### After

```python
from abc import ABC, abstractmethod

class Employee(ABC):
    def __init__(self, name, salary=0):
        self.name = name
        self.salary = salary

    @abstractmethod
    def calculate_bonus(self):
        pass

class Engineer(Employee):
    def calculate_bonus(self):
        return self.salary * 0.1

class Salesman(Employee):
    def __init__(self, name, salary=0, sales=0):
        super().__init__(name, salary)
        self.sales = sales

    def calculate_bonus(self):
        return self.salary * 0.2 + self.sales * 0.05

class Manager(Employee):
    def calculate_bonus(self):
        return self.salary * 0.3
```

---

## Change Value to Reference

Store shared entities in an explicit repository or registry so multiple owners reference the same instance instead of duplicating copies.

### Motivation

- Updates to a shared entity should be visible everywhere it is referenced
- Avoid creating duplicate instances for the same identity

### Before

```python
class Customer:
    def __init__(self, customer_id, name):
        self.id = customer_id
        self.name = name

class Order:
    def __init__(self, customer_data):
        self.customer = Customer(customer_data["id"], customer_data["name"])

# Each Order creates its own Customer copy
```

### After

```python
class Customer:
    def __init__(self, customer_id, name):
        self.id = customer_id
        self.name = name

class CustomerRepository:
    def __init__(self):
        self._customers = {}

    def register(self, customer_id, name):
        if customer_id not in self._customers:
            self._customers[customer_id] = Customer(customer_id, name)
        return self._customers[customer_id]

    def get(self, customer_id):
        return self._customers[customer_id]

class Order:
    def __init__(self, customer_data, repository):
        self.customer = repository.register(
            customer_data["id"],
            customer_data["name"],
        )

# Orders with the same customer ID share the same Customer instance (with name preserved)
# Pass an explicit repository instance to avoid hidden mutable global/class state
```

---

## Encapsulate Collection

Prevent callers from mutating an internal collection directly by returning a copy and exposing explicit mutator methods.

### Motivation

- Prevent unintended external mutations of internal state
- Make collection updates easy to track and validate

### Before

```python
class Person:
    def __init__(self):
        self.courses = []  # mutable from outside

# Caller
person.courses.append(Course("Math"))
person.courses.clear()  # bypasses Person invariants
```

### After

```python
class Person:
    def __init__(self):
        self._courses = []

    @property
    def courses(self):
        return list(self._courses)  # return a copy

    def add_course(self, course):
        self._courses.append(course)

    def remove_course(self, course):
        self._courses.remove(course)

# Caller
person.add_course(Course("Math"))
# person.courses.clear()  # modifies only the returned copy
```

---

## Rename Field

Give a field a clear, intention-revealing name and update all references in sync.

### Motivation

- Field names outlive single functions and affect every reader of the class or record
- Clear names remove the need to inspect usage sites just to infer what a field holds

### Before

```python
class Organization:
    def __init__(self):
        self.n = ""  # unclear abbreviation
```

### After

```python
class Organization:
    def __init__(self):
        self.name = ""
```

---

## Replace Derived Variable with Query

Compute derivable state on demand instead of storing and manually synchronizing a cached field.

### Motivation

- Eliminate stale or out-of-sync state caused by forgetting to update the derived field
- Make the single source of truth explicit

### Before

```python
class ProductionPlan:
    def __init__(self):
        self._production = 0
        self._adjustments = []

    def apply_adjustment(self, adjustment):
        self._adjustments.append(adjustment)
        self._production += adjustment.amount  # manually updated derived value
```

### After

```python
class ProductionPlan:
    def __init__(self):
        self._adjustments = []

    @property
    def production(self):
        return sum(adj.amount for adj in self._adjustments)

    def apply_adjustment(self, adjustment):
        self._adjustments.append(adjustment)
```
