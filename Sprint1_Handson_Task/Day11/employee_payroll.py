
class Employee:
    def __init__(self, name, employee_id, basic_salary):
        self.name = name
        self.employee_id = employee_id
        self.basic_salary = basic_salary

    def calculate_salary(self):
        return self.basic_salary

class Manager(Employee):
    def __init__(self, name, employee_id, basic_salary, team_size):
        super().__init__(name, employee_id, basic_salary)
        self.team_size = team_size


class Engineer(Employee):
    def __init__(self, name, employee_id, basic_salary, project_bonus):
        super().__init__(name, employee_id, basic_salary)
        self.project_bonus = project_bonus

    def calculate_salary(self):
        return self.basic_salary + self.project_bonus
    
class Intern(Employee):
    def __init__(self, name, employee_id, basic_salary):
        super().__init__(name, employee_id, basic_salary)

    def calculate_salary(self):
        return self.basic_salary * 0.8
    
class ConsultantMixin:
    def consultant_details(self):
        return "External Consultant"

class Consultant(Engineer, ConsultantMixin):
    pass

def payroll(employees):
    print("\nPAYROLL REPORT")

    for employee in employees:
        print("Name:", employee.name)
        print("Employee ID:", employee.employee_id)
        print("Salary:", employee.calculate_salary())
        print()

manager = Manager("Arun", 101, 50000, 5)

engineer = Engineer("Bala", 102, 40000, 5000)

intern = Intern("Kumar", 103, 20000)

consultant = Consultant("Ravi", 104, 60000, 10000)



print("Manager:", manager.name)
print("Team Size:", manager.team_size)

print("\nConsultant:", consultant.name)
print(consultant.consultant_details())

print("\nConsultant MRO:")
print(Consultant.__mro__)

employees = [manager, engineer, intern, consultant]

payroll(employees)
