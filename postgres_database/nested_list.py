if __name__ == '__main__':
    # students = {"rahul":20,"suman":21,"aditya":21,"dev":22}
    # students_grade = list(students)
    # print(type(students_grade))

    students_grade = []
    for i in range(int(input("Enter students:"))):
        name = input("Enter names :")
        score = float(input("Enter scores :"))
        students_grade.append([name,score])
    sorted_scores = sorted(list(set(x[1] for x in students_grade)))
    lowest = sorted_scores[0]
    second_lowest = sorted_scores[1]
    

    low_final_list = []
    for student in students_grade:
        if lowest == student[0]:
            low_final_list.append(student[0])
        elif second_lowest == student[1]:
            low_final_list.append(student[0])
        

    for student in sorted(low_final_list):
        print(student)