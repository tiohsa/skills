# Code Smells

Signs that refactoring may be needed, along with common treatments. Code examples use Python to illustrate language-agnostic smells; apply equivalent idioms in the target language.

## Table of Contents

- [Method-Related Smells](#method-related-smells)
- [Class-Related Smells](#class-related-smells)
- [Change-Prevention Smells](#change-prevention-smells)
- [Unnecessary Complexity](#unnecessary-complexity)
- [Coupling](#coupling)
- [Smell Detection Checklist](#smell-detection-checklist)

---

## Method-Related Smells

### Long Method

**Symptom**: A function is too long to understand quickly.

**Treatment**:
- Extract Function
- Replace Temp with Query
- Decompose Conditional

```python
# Consider splitting functions that exceed ~20 lines or mix responsibilities
def process_order(order):
    # 50+ lines of validation, pricing, persistence, and notification...
    ...
```

---

### Long Parameter List

**Symptom**: A function takes too many parameters (4 or more).

**Treatment**:
- Introduce Parameter Object
- Preserve Whole Object
- Replace Parameter with Query

```python
# Bad: too many parameters
def create_user(name, email, age, street, city, zip_code, phone):
    ...

# Good: group related parameters into objects
def create_user(profile: UserProfile, address: Address):
    ...
```

---

## Class-Related Smells

### Large Class

**Symptom**: A class owns too many responsibilities.

**Treatment**:
- Extract Class
- Extract Subclass
- Extract Interface

```python
# Bad: too many responsibilities
class User:
    def save(self): ...
    def validate(self): ...
    def send_email(self): ...
    def generate_report(self): ...
    def calculate_stats(self): ...
```

---

### Data Clumps

**Symptom**: The same group of values repeatedly appears together across signatures or fields.

**Treatment**:
- Extract Class
- Introduce Parameter Object

```python
# Bad: repeated group of coordinates
def set_location(latitude, longitude, altitude): ...
def get_distance(lat1, lon1, alt1, lat2, lon2, alt2): ...

# Good: extract a dedicated class
class GeoLocation:
    def __init__(self, lat, lon, alt):
        self.lat = lat
        self.lon = lon
        self.alt = alt

def set_location(location: GeoLocation): ...
```

---

### Primitive Obsession

**Symptom**: Primitive types are overused to represent domain concepts with validation, formatting, or comparison rules.

**Treatment**:
- Replace Primitive with Object
- Replace Type Code with Subclasses
- Replace Type Code with State/Strategy

```python
# Bad: raw primitives
phone = "555-0100"
money = 1000

# Good: domain objects
phone = PhoneNumber("555-0100")
money = Money(1000, Currency.USD)
```

---

### Switch Statements

**Symptom**: The same `switch` / `if-elif-else` chain branching on a type or category code is duplicated in multiple places, requiring edits across several sites whenever a new case is added.

**Treatment**:
- Decompose Conditional
- Replace Conditional with Lookup Table (for simple value/function mappings)
- Replace Conditional with Polymorphism (for distinct multi-branch behavior across multiple call sites)

```python
# Bad: repeated type/category branching across multiple functions
def shipping_rate(tier):
    if tier == "standard":
        return 5
    elif tier == "express":
        return 15
    elif tier == "overnight":
        return 30
    return 5

def estimated_days(tier):
    if tier == "standard":
        return 5
    elif tier == "express":
        return 2
    elif tier == "overnight":
        return 1
    return 5
```

---

## Change-Prevention Smells

### Divergent Change

**Symptom**: One class is modified repeatedly for several unrelated reasons.

**Treatment**:
- Extract Class
- Split Phase

```python
# Bad: multiple reasons to change
class Report:
    def calculate_data(self): ...  # changes when data processing changes
    def format_html(self): ...     # changes when HTML layout changes
    def format_pdf(self): ...      # changes when PDF layout changes
```

---

### Shotgun Surgery

**Symptom**: A single logical change requires small edits across many classes.

**Treatment**:
- Move Function
- Move Field
- Combine Functions into Class

---

### Feature Envy

**Symptom**: A method relies more heavily on another class's data than on its own.

**Treatment**:
- Move Function
- Extract Function

```python
# Bad: depends primarily on Customer data
class Order:
    def get_full_address(self):
        return f"{self.customer.street}, {self.customer.city}"

# Good: move the behavior to Customer
class Customer:
    def get_full_address(self):
        return f"{self.street}, {self.city}"
```

---

## Unnecessary Complexity

### Dead Code

**Symptom**: Functions, branches, variables, or classes appear to be unused.

**Treatment**:
- Verify dynamic, external, or public API references first (for example reflection, serialization, plugin registries, CLI/route bindings, or exported library symbols), then remove safely.

---

### Speculative Generality

**Symptom**: Abstractions, hooks, or parameters added only for hypothetical future needs.

**Treatment**:
- Collapse Hierarchy
- Inline Function
- Remove Dead Code (after verifying dynamic/external/public references first)

---

### Duplicate Code

**Symptom**: The same or nearly identical logic appears in multiple places.

**Treatment**:
- Extract Function
- Pull Up Method
- Form Template Method

---

## Coupling

### Message Chains

**Symptom**: Callers navigate through long chains of objects (`a.b.c.d`).

**Treatment**:
- Hide Delegate
- Extract Function

```python
# Bad: long navigation chain
city = order.customer.address.city

# Good: hide the delegation
city = order.get_shipping_city()
```

---

### Inappropriate Intimacy

**Symptom**: Classes know too much about each other's internal state or implementation details.

**Treatment**:
- Move Function
- Move Field
- Extract Class

---

## Smell Detection Checklist

| Check | Likely Smell |
| --- | --- |
| Function exceeds ~20 lines or mixes responsibilities? | Long Method |
| Function has 4 or more parameters? | Long Parameter List |
| Class exceeds ~300 lines or serves multiple actors? | Large Class |
| Same group of values passed together in multiple places? | Data Clumps |
| Same `switch` / `if-elif-else` branching duplicated in multiple places? | Switch Statements |
| Domain concepts represented as raw strings or numbers? | Primitive Obsession |
| Method uses another class's data more than its own? | Feature Envy |
| Code appears unused (verify dynamic/external/public references first)? | Dead Code |
