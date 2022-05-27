# # records = [['Rahul',68],['Suman',69],['Aditya',58],['Rani',74]]

# list1 = {"Rahul":64,"Suman":65,"Aditya":65,"Dev":67}
# new_list = list(list1.items())
# print(type(new_list))
# name = list(list1.keys())
# print(type(name))
# score = list(list1.values())
# print(type(score))

# def find_len(list1):
#     length = len(list1)
#     list1.sort()
#     if score[0] == score[1],score[2],score[3] or score[1] == score[0],score[2],score[3] or 
#     score[2] == score[0],score[1],score[3] or score[3] == score[0],score[1],score[2]

#     print("Second Smallest element is:", list1[1])
 

# length = find_len(score)
# Name_in_alfabetical_order = sorted(name)
# print(Name_in_alfabetical_order)

if __name__ == '__main__':
    lis=[]
    for i in range(int(input("Enter Your Values :"))):
        name = input("Enter your Names :")
        score = float(input("Enter your score :"))
        
        lis.append([name,score])
    
    lis.sort(key=lambda lis:lis[1])
    
    second_lowest=[]
    for i in range(len(lis)):
        if lis[i][1]!=lis[0][1]:
            second_lowest.append(lis[i][0])
            for j in range(i+1,len(lis)):
                if lis[j][1]==lis[i][1]:
                    second_lowest.append(lis[j][0])
                else:
                    break
            break
        else:
            continue

    second_lowest.sort()
    for i in second_lowest:
        print(i)
