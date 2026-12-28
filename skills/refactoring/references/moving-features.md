# Moving Features

Refactoring techniques for moving behavior and data to the class or module where they belong. Code examples use Python to illustrate language-agnostic refactoring mechanics; adapt idioms and type checks to the target language.

## Table of Contents

- [Move Function](#move-function)
- [Move Field](#move-field)
- [Extract Class](#extract-class)
- [Inline Class](#inline-class)
- [Hide Delegate](#hide-delegate)
- [Remove Middle Man](#remove-middle-man)

---

## Move Function

Move a function to the class whose data and responsibilities it uses most.

### Motivation

- The function references another class's data more than its own
- Improve cohesion and modularity

### Before

```python
class AccountType:
    def __init__(self, is_premium):
        self.is_premium = is_premium

class Account:
    def __init__(self, account_type, days_overdrawn):
        self.account_type = account_type
        self.days_overdrawn = days_overdrawn

    def overdraft_charge(self):
        if self.account_type.is_premium:
            result = 10
            if self.days_overdrawn > 7:
                result += (self.days_overdrawn - 7) * 0.85
            return result
        else:
            return self.days_overdrawn * 1.75
```

### After

```python
class AccountType:
    def __init__(self, is_premium):
        self.is_premium = is_premium

    def overdraft_charge(self, days_overdrawn):
        if self.is_premium:
            result = 10
            if days_overdrawn > 7:
                result += (days_overdrawn - 7) * 0.85
            return result
        else:
            return days_overdrawn * 1.75

class Account:
    def __init__(self, account_type, days_overdrawn):
        self.account_type = account_type
        self.days_overdrawn = days_overdrawn

    def overdraft_charge(self):
        return self.account_type.overdraft_charge(self.days_overdrawn)
```

---

## Move Field

Move a field to the class that owns or primarily manipulates it, preserving existing attribute access and mutability during the transition.

### Motivation

- The field is more closely associated with another class
- Keep related state grouped together cleanly

### Before

```python
class Customer:
    def __init__(self):
        self.name = ""
        self.discount_rate = 0.0  # belongs to the contract

class Contract:
    def __init__(self):
        self.start_date = None
```

### After

```python
class Contract:
    def __init__(self):
        self.start_date = None
        self.discount_rate = 0.0

class Customer:
    def __init__(self):
        self.name = ""
        self.contract = Contract()

    @property
    def discount_rate(self):
        return self.contract.discount_rate

    @discount_rate.setter
    def discount_rate(self, value):
        self.contract.discount_rate = value
```

---

## Extract Class

Split a class with too many responsibilities into two focused classes.

### Motivation

- A class is growing too large or changing for multiple reasons
- A subset of fields and methods always changes together

### Before

```python
class Person:
    def __init__(self):
        self.name = ""
        self.office_area_code = ""
        self.office_number = ""

    def telephone_number(self):
        return f"({self.office_area_code}) {self.office_number}"
```

### After

```python
class TelephoneNumber:
    def __init__(self, area_code="", number=""):
        self.area_code = area_code
        self.number = number

    def __str__(self):
        return f"({self.area_code}) {self.number}"

class Person:
    def __init__(self):
        self.name = ""
        self.office_telephone = TelephoneNumber()

    def telephone_number(self):
        return str(self.office_telephone)
```

---

## Inline Class

Fold a class that no longer carries enough responsibility back into its caller.

### Motivation

- The class does almost nothing on its own
- Earlier refactorings moved most of its behavior elsewhere

### Before

```python
class TrackingInfo:
    def __init__(self, shipping_company, tracking_number):
        self.shipping_company = shipping_company
        self.tracking_number = tracking_number

class Shipment:
    def __init__(self):
        self.tracking_info = TrackingInfo("", "")
```

### After

```python
class Shipment:
    def __init__(self):
        self.shipping_company = ""
        self.tracking_number = ""
```

---

## Hide Delegate

Add a delegating method on a collaborator so callers do not reach through its internal structure.

### Motivation

- Callers know too much about internal object chains
- Reduce coupling and improve encapsulation

### Before

```python
# Client code navigates through department
manager = person.department.manager
```

### After

```python
class Person:
    def __init__(self, department):
        self.department = department

    def get_manager(self):
        return self.department.manager

# Client code asks Person directly
manager = person.get_manager()
```

---

## Remove Middle Man

Expose the delegate directly when a class accumulates too many trivial pass-through methods.

### Motivation

- Almost every new method on the delegate forces another forwarding method on the wrapper class
- Pass-through boilerplate obscures the class's real responsibilities

### Before

```python
class Person:
    def __init__(self, department):
        self._department = department

    def get_manager(self):
        return self._department.manager

    def get_department_code(self):
        return self._department.code

    def get_department_name(self):
        return self._department.name
    # Too many trivial forwarding methods...
```

### After

```python
class Person:
    def __init__(self, department):
        self._department = department

    @property
    def department(self):
        return self._department

# Client accesses the delegate directly
manager = person.department.manager
```
