def get_valid_name():
    while True:
        name = input("Enter the student's name: ").strip()

        if name:
            return name

        print("Invalid name. Please enter a name.")


def get_valid_mark(mark_number):
    while True:
        try:
            mark = int(input(f"Enter mark {mark_number}: "))

            if 0 <= mark <= 100:
                return mark

            print("Invalid mark. Enter a mark from 0 to 100.")
        except ValueError:
            print("Invalid mark. Enter a whole number.")


student_name = get_valid_name()
marks = [get_valid_mark(number) for number in range(1, 6)]

average = sum(marks) / len(marks)
final_result = "Pass" if average >= 50 else "Fail"

print("\nStudent name:", student_name)
print("Marks:", marks)
print("Average mark:", average)
print("Final result:", final_result)