import datetime, ntpath, requests
import json, os, psycopg2
from csv import reader
from django.conf import settings
from psycopg2 import OperationalError

from .models import *
from django.core.exceptions import ObjectDoesNotExist

SEDA_API = "https://seda-dev.mycleancity.nl/signals/v1/public"

SEDA_DEV_API = "https://seda-dev.mycleancity.nl/signals/v1/public"


# SEDA_API = os.getenv('SEDA_API_WITHOUT_AI') >> # For ACC and PROD


def Process_Category(updated_by):
    global file_name
    dict = []
    # Get the File Name from Category_File Model
    query = Category_file.objects.all()
    for i in query:
        file_name = ntpath.basename(str(i.file))
    # Delete first Existing category data from database
    Category.objects.all().delete()
    with open('media/category_csv/{}'.format(file_name), 'r') as read_obj:
        # pass the file object to reader() to get the reader object
        next(read_obj)  # Skip the header row.
        csv_reader = reader(read_obj)
        data = []
        # Iterate over each row in the csv using reader object
        for row in csv_reader:
            # row variable is a list that represents a row in csv
            try:
                """
                # Mantis issue 715
                if category contains slash (/) then it will not imported.
                It will show in response which categories are not able to import.
                """
                if row[2].__contains__("/") or row[3].__contains__("/") or row[4].__contains__("/") or row[
                    5].__contains__("/"):
                    data.append(row[0] + " " + row[2] + " " + row[3] + " " + row[4] + " " + row[5])
                else:
                    Category.objects.create(item_id=row[0], status=row[1], category1=row[2], category2=row[3],
                                            category3=row[4],
                                            category4=row[5], afdeling=row[6], routing=row[7],
                                            public=True if row[8] == "1" else False,
                                            herrouteerbaar=row[9],
                                            ai=True if row[10] == "1" else False,
                                            seda=True if row[11] == "1" else False,
                                            afval=True if row[12] == "1" else False,
                                            mcc=True if row[13] == "1" else False,
                                            mba=True if row[14] == "1" else False,
                                            scheveningen=True if row[15] == "1" else False,
                                            fractie=row[16],
                                            type_inzamelmiddel=row[17],
                                            melding_categorie=row[18],
                                            commentaar=row[19],
                                            key_hms=row[20],
                                            key_seda=row[21],
                                            is_active=True if row[22] == "1" else False,
                                            cat1EN=row[24],
                                            cat2EN=row[25],
                                            cat3EN=row[26],
                                            cat4EN=row[27],
                                            extra_properties={'imported': False,
                                                              'created_at': str(datetime.datetime.now()),
                                                              "updated_by": updated_by}
                                            )
                dict = ["CSV Data  Populated in Database"]
                dict = [{"not_imported_category": data}]
            except Exception as e:
                dict.append(e)
        return dict


"""
Mantis issue 451
File type should be CSV.
Mapped category File contain 2 recommended column >> seda_category_id, item_id
IN CSV order or column should be >>
seda_category_id >> row [1]
item_id >> row[2]
Other Columns are not recommended.
seda_category_id >> Representation on seda category ID >> Can be Empty
item_id >> Representation of Client Category ID >> Must Not be Empty
item_id will be remained same Forever only change will be in seda_category_id
Do not Place characters in seda_category_id and item_id it must be integer.
"""


def Process_Category_Mapping(updated_by):
    global file_name
    dict = []
    # Get the File Name from Mapped_Category_file Model
    query = Mapped_Category_file.objects.all()
    for i in query:
        file_name = ntpath.basename(str(i.file))
    # Delete first Existing category data from database
    with open('media/mapped_category/{}'.format(file_name), 'r') as read_obj:
        # pass the file object to reader() to get the reader object
        next(read_obj)  # Skip the header row.
        csv_reader = reader(read_obj)
        # Iterate over each row in the csv using reader object
        for row in csv_reader:
            # row variable is a list that represents a row in csv
            try:
                if row[1] == "":
                    row[1] = 0
                    # Putting 0 if seda_category_id is blank.
                try:
                    query = Mapped_Category_ID.objects.get(client_category_id=(row[2]))
                    query.seda_category_id = int(row[1])
                    query.save()
                    print("---------- >> Client Category ID {} Found Performed Update. << ----------".format(
                        query.client_category_id))
                except Exception as e:
                    # If there are duplicate Entries in Data it will delete and create new one as per provided sheet
                    duplicate_query = Mapped_Category_ID.objects.filter(client_category_id=(row[2]))
                    if len(duplicate_query) > 1:
                        for one_id in duplicate_query:
                            one_id.delete()
                            print("---------- >> Duplicate Records Deleted. << ----------")
                        new_create_query = Mapped_Category_ID.objects.create(seda_category_id=int(row[1]),
                                                                             client_category_id=row[2],
                                                                             extra_properties={
                                                                                 'created_at': str(
                                                                                     datetime.datetime.now()),
                                                                                 "updated_by": updated_by})
                    elif len(duplicate_query) == 0:
                        # If there are no Entries in Data it will create new one as per provided sheet
                        print("---------- >> Client Category ID {} Not Found Performed Creation. << ----------".format(
                            query.client_category_id))
                        new_create_query = Mapped_Category_ID.objects.create(seda_category_id=int(row[1]),
                                                                             client_category_id=row[2],
                                                                             extra_properties={
                                                                                 'created_at': str(
                                                                                     datetime.datetime.now()),
                                                                                 "updated_by": updated_by})
                dict = ["CSV Data  Populated in Database"]
            except Exception as e:
                dict.append(e)
                return dict
        # Main Mapping Process to Update Existing Category on SEDA Database
        diff_category = []
        failed_update = []
        new_category = []
        failed_create = []
        database_connection_error = []
        client_category_query = Category.objects.all()
        j = 0
        dept_mapping = {"HVB": "24", "HWB": "25", "Milieubeheer": "22", "Waterbeheersing": "26",
                        "Handhavingsorganisatie": "27", "HMS": "28", "Meldkamer": "30"}

        try:
            connection = psycopg2.connect(user="signals",
                                          password="insecure",
                                          host="localhost",
                                          port="5409",  # 5409
                                          database="signals_1") # For ACC and DEV it is signals_1
            cursor = connection.cursor()
        except OperationalError as err:
            database_connection_error.append({
                "Error": "Connection Lost",
                "info": str(err)
            })
            dict.append({
                "database_connection_error": database_connection_error,
            })
            return dict

        for i in client_category_query:
            j = j + 1
            mapped_category_id = Mapped_Category_ID.objects.get(client_category_id=i.item_id)
            # Get the Particular Existing SEDA category
            if mapped_category_id.seda_category_id != "0":
                """
                To Perform Update on Existing category in Database
                """
                seda_category_api = f"{SEDA_DEV_API}/category/retrieve/{mapped_category_id.seda_category_id}"  # Push category to DEV
                seda_request = requests.get(seda_category_api)
                if seda_request.status_code == 200:
                    seda_category_update_api = f"{SEDA_DEV_API}/category/update"
                    category_query = Category.objects.get(item_id=i.item_id)
                    category_department = Assign_Department(routing=category_query.routing,
                                                            afdeling=category_query.afdeling)
                    body = {
                        "id": mapped_category_id.seda_category_id,
                        "category_level_name1": category_query.category1,
                        "category_level_name2": category_query.category2,
                        "category_level_name3": category_query.category3,
                        "category_level_name4": category_query.category4,
                        "category_is_public": category_query.public,
                        "category_is_active": category_query.is_active,
                        "category_code": "NoUpdates",  # If it is NoUpdates Then do not update AI code.
                        "extra_properties_department": int(dept_mapping[category_department]),
                        "english_translation": {
                            "category1": category_query.cat1EN,
                            "category2": category_query.cat2EN,
                            "category3": category_query.cat3EN,
                            "category4": category_query.cat4EN
                        },
                        "department": int(dept_mapping[category_department])
                    }
                    seda_category_update_request = requests.post(seda_category_update_api, json=body)
                    if seda_category_update_request.status_code == 200:
                        print("---------- >> Updated Category ID: {} & Client ID {} << ----------".format(body["id"],
                                                                                                          i.item_id))
                    else:
                        print("---------- >> Failed to Update Category ID: {} & Client ID {}  << ----------".format(
                            body["id"], i.item_id))
                        failed_update.append(
                            {
                                "Client_category_id": i.item_id,
                                "Client_category": "{} {} {} {}".format(i.category1, i.category2,
                                                                        i.category3,
                                                                        i.category4),
                                "Seda_Category": "{} {}".format(category_json["id"], category_json["filter_label"]),
                                "client_category_is_active": i.is_active,
                                "seda_active": category_json["is_active"]
                            }
                        )
                        dict.append(failed_update)
                    category_json = seda_request.json()
                    diff_category.append(
                        {
                            "id": j,
                            "Client_category_id": i.item_id,
                            "Client_category": "{} {} {} {}".format(i.category1, i.category2, i.category3,
                                                                    i.category4),
                            "Seda_Category": "{} {}".format(category_json["id"], category_json["filter_label"]),
                            "client_category_is_active": True if i.is_active is True else False,
                            "seda_active": True if category_json["is_active"] is True else False
                        }
                    )
                else:
                    print("---------- >> Failed to Fetch Record for ID: {} << ----------".format(
                        mapped_category_id.seda_category_id))
            elif mapped_category_id.seda_category_id == "0":
                """
                To Import New category From Client Sheet to Database.
                """
                category_query = Category.objects.get(item_id=i.item_id)
                category_department = Assign_Department(routing=category_query.routing,
                                                        afdeling=category_query.afdeling)
                seda_category_create_api = f"{SEDA_DEV_API}/category/create"
                create_body = {
                    "category_level_name1": i.category1,
                    "category_level_name2": i.category2,
                    "category_level_name3": i.category3,
                    "category_level_name4": i.category4,
                    "category_code": "",
                    "category_is_active": i.is_active,
                    "category_is_public": i.public,
                    "department": int(dept_mapping[category_department]),
                    "extra_properties_department": int(dept_mapping[category_department]),
                    "english_translation": {
                        "category1": i.cat1EN,
                        "category2": i.cat2EN,
                        "category3": i.cat3EN,
                        "category4": i.cat4EN
                    }
                }
                new_category.append(
                    {
                        "Client_category_id": i.item_id,
                        "Client_category": "{} {} {} {}".format(i.category1, i.category2,
                                                                i.category3,
                                                                i.category4),
                        "Client_category_is_active": i.is_active,
                        "Client_category_is_public": i.public,
                        "routing": i.routing
                    }
                )
                create_category_request = requests.post(seda_category_create_api, json=create_body)
                if create_category_request.status_code == 200:
                    create_category_data = create_category_request.json()
                    print("---------- >> Created New Category and Provided Mapping {} {} << ----------".format(
                        create_category_data["id"], i.item_id))
                    """
                    Below 3 line will add New created SEDA category ID in Mapping table.
                    """
                    get_mapped_query = Mapped_Category_ID.objects.get(client_category_id=i.item_id)
                    get_mapped_query.seda_category_id = create_category_data["id"]
                    get_mapped_query.save()
                    new_category.append(
                        {
                            "Client_category_id": i.item_id,
                            "Client_category": "{} {} {} {}".format(i.category1, i.category2,
                                                                    i.category3,
                                                                    i.category4),
                            "Seda_Category": "{}".format(create_category_data["id"]),
                            "Client_category_is_active": i.is_active,
                            "Client_category_is_public": i.public,
                            "routing": i.routing
                        }
                    )
                else:
                    print("---------- >> Failed to Create New Category Using API {} << ----------".format(i.item_id))
                    print("---------- >> Started Inserting Using Postgres {} << ----------".format(i.item_id))
                    list_category_api = "https://seda-dev.mycleancity.nl/signals/v1/public/local_category_list/"
                    list_category_api_response = requests.get(list_category_api)
                    if list_category_api_response.status_code == 200:
                        all_category = list_category_api_response.json()
                        category_list = []
                        for k in all_category:
                            category_list.append(int(k["id"]))
                        max_category_id = max(category_list)
                        max_category_id = max_category_id + 1
                        try:
                            postgres_insert_query = """INSERT INTO signals_category (id, name, handling, parent_id, slug, is_active, description, handling_message, 
                            category_level_name1, category_level_name2, category_level_name3, category_level_name4, city_id, country_id, 
                            filter_label, is_public, extra_properties)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
                            record_to_insert = (
                                int(max_category_id + 1), 'Afval', 'REST', None, 'slug', i.is_active, None, None,
                                i.category1, i.category2, i.category3, i.category4, 1, 1,
                                str(i.category1 + "-" + i.category2 + "-" + i.category3 + "-" + i.category4), i.public,
                                None)
                            cursor.execute(postgres_insert_query, record_to_insert)
                            connection.commit()
                        except Exception as e:
                            dict.append({
                                "insert_fail": str(e),
                                "category_id": i.item_id,
                                "category": str(i.category1 + "-" + i.category2 + "-" + i.category3 + "-" + i.category4)
                            })
                        get_mapped_query = Mapped_Category_ID.objects.get(client_category_id=i.item_id)
                        get_mapped_query.seda_category_id = max_category_id
                        get_mapped_query.save()
                        seda_category_api = f"{SEDA_DEV_API}/category/retrieve/{int(max_category_id + 1)}"
                        req_seda_category_api = requests.get(seda_category_api)
                        if req_seda_category_api.status_code == 200:
                            data_req_seda_category_api = req_seda_category_api.json()
                            seda_category_update_api_2 = f"{SEDA_DEV_API}/category/update"
                            update_body = {
                                "id": data_req_seda_category_api["id"],
                                "category_level_name1": data_req_seda_category_api["category_level_name1"],
                                "category_level_name2": data_req_seda_category_api["category_level_name2"],
                                "category_level_name3": data_req_seda_category_api["category_level_name3"],
                                "category_level_name4": data_req_seda_category_api["category_level_name4"],
                                "category_is_public": category_query.public,
                                "category_is_active": category_query.is_active,
                                "category_code": "NoUpdates",  # If it is NoUpdates Then do not update AI code.
                                "extra_properties_department": int(dept_mapping[category_department]),
                                "english_translation": {
                                    "category1": i.cat1EN,
                                    "category2": i.cat2EN,
                                    "category3": i.cat3EN,
                                    "category4": i.cat4EN
                                },
                                "department": int(dept_mapping[category_department])
                            }
                            req_seda_category_update_api = requests.post(seda_category_update_api_2, json=update_body)
                            if req_seda_category_update_api.status_code == 200:
                                print("---------- >> Updated Category ID: {} << ----------".format(body["id"]))
                            else:
                                failed_update.append(
                                    {
                                        "postgres_fail": "",
                                        "Client_category_id": i.item_id,
                                        "Client_category": "{} {} {} {}".format(i.category1, i.category2,
                                                                                i.category3,
                                                                                i.category4),
                                        "Seda_Category": "{} {}".format(category_json["id"],
                                                                        category_json["filter_label"]),
                                        "client_category_is_active": i.is_active,
                                        "seda_active": category_json["is_active"]
                                    }
                                )
                                dict.append(failed_update)
                    else:
                        print("---------- >> Failed to Fetch List of Categories {} << ----------".format(
                            list_category_api_response.json()))

        json_string = json.dumps(diff_category)
        dict.append({
            "new_category_count": len(new_category),
            "new_category": new_category,
            "failed_create_category_count": len(failed_create),
            "failed_category": failed_create
        })
        with open('media/mapped_category/category_diff.json', 'w') as f:
            f.write(json_string)
        return dict


def Assign_Department(routing, afdeling):
    if afdeling == "HMS" and routing == "Gatewayservice":
        category_department = "HMS"
    elif afdeling == "Milieubeheer" and routing == "Mobiele beheerder":
        category_department = "Milieubeheer"
    elif afdeling == "HWB" and routing == "Facilitator app":
        category_department = "HWB"
    elif afdeling == "HVB" and routing == "Facilitator app":
        category_department = "HVB"
    elif afdeling == "Handhavingsorganisatie" and routing == "Mobiele beheerder":
        category_department = "Handhavingsorganisatie"
    elif afdeling == "Meldkamer" and routing == "":
        category_department = "Meldkamer"
    else:
        category_department = "Milieubeheer"
    return category_department


def ACC_PROD_Category_Update(updated_by, sender_url, receiver):
    """
    Function to GO from DEV to ACC or PROD
    """
    output = []
    failed_update = []
    new_category = []
    receiver_connection_error = []
    sender_connection_error = []
    database_connection_error = []
    # Make Sure You have Port Forwarded for Receiver Instance Database (SEDA Backend DB)
    try:
        connection = psycopg2.connect(user="signals",
                                      password="insecure",
                                      host="localhost",
                                      port="5409",  # 5409
                                      database="signals_1")  # For ACC and DEV new database is signals_1
        cursor = connection.cursor()
    except OperationalError as err:
        database_connection_error.append({
            "Error": "Connection Lost",
            "info": str(err)
        })
        output.append({
            "database_connection_error": database_connection_error,
        })
        return output

    if receiver == "ACC":
        retrive_category_api = "https://seda-acc.mycleancity.nl/signals/v1/public/category/retrieve"
        update_category_api = "https://seda-acc.mycleancity.nl/signals/v1/public/category/update"

    elif receiver == "PROD":
        retrive_category_api = "https://seda.mycleancity.nl/signals/v1/public/category/retrieve"
        update_category_api = "https://seda.mycleancity.nl/signals/v1/public/category/update"
    else:
        output.append(
            {
                "Error": "Please Use ACC or PROD for receiver"
            }
        )
        return output

        # GET List of All Categories from SENDER Instance Database
    sender_req = requests.get(sender_url)
    if sender_req.status_code == 200:
        sender_data = sender_req.json()
        for i in sender_data:
            # Retrieve ID from Receiver
            receiver_req = requests.get("{}/{}".format(retrive_category_api, int(i["id"])))
            if receiver_req.status_code == 200:
                body = {
                    "id": i["id"],
                    "category_level_name1": i["category_level_name1"],
                    "category_level_name2": i["category_level_name2"],
                    "category_level_name3": i["category_level_name3"],
                    "category_level_name4": i["category_level_name4"],
                    "category_is_public": i["is_public"],
                    "category_is_active": i["is_active"],
                    "category_code": "NoUpdates",  # If it is NoUpdates Then do not update AI code.
                    "extra_properties_department": int(i["departments"][0]),
                    "english_translation": {
                        "category1": i["extra_properties"]["EN"]["category1"],
                        "category2": i["extra_properties"]["EN"]["category2"],
                        "category3": i["extra_properties"]["EN"]["category3"],
                        "category4": i["extra_properties"]["EN"]["category4"]
                    },
                    "department": int(i["departments"][0])
                }
                update_req = requests.post(update_category_api, json=body)
                if update_req.status_code == 200:
                    print("---------- >> Updated Category ID {} << ----------".format(i["id"]))
                else:
                    print(update_req.json())
                    if i["category_level_name4"] == None:
                        i["category_level_name4"] = ''
                    else:
                        i["category_level_name4"] = i["category_level_name4"]
                    failed_update.append(
                        {
                            "seda_id": i["id"],
                            "category": i["category_level_name1"] + "," + i["category_level_name2"] + "," + i[
                                "category_level_name3"] + "," + i["category_level_name4"],
                            "error": update_req.json()
                        }
                    )
            elif receiver_req.status_code == 404:
                # If that category is not found at Receiver END then need to create Same ID using Postgres
                try:
                    if i["category_level_name4"] is None:
                        i["category_level_name4"] = ''
                    else:
                        i["category_level_name4"] = i["category_level_name4"]
                    postgres_insert_query = """INSERT INTO signals_category (id, name, handling, parent_id, slug, is_active, 
                    description, handling_message, category_level_name1, category_level_name2, category_level_name3, 
                    category_level_name4, city_id, country_id, filter_label, is_public, extra_properties)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
                    record_to_insert = (
                        int(i["id"]), 'Afval', 'REST', None, 'demo', i["is_active"], None, None,
                        i["category_level_name1"], i["category_level_name2"],
                        i["category_level_name3"], i["category_level_name4"], None, 1,
                        i["category_level_name1"] + i["category_level_name2"] + i["category_level_name3"] + i[
                            "category_level_name4"],
                        i["is_public"], json.dumps(i["extra_properties"]))
                    cursor.execute(postgres_insert_query, record_to_insert)
                    connection.commit()
                    if i["category_level_name4"] is None:
                        i["category_level_name4"] = ''
                    else:
                        i["category_level_name4"] = i["category_level_name4"]
                    new_category.append(
                        {
                            "seda_id": i["id"],
                            "category": i["category_level_name1"] + "," + i["category_level_name2"] + "," + i[
                                "category_level_name3"] + "," + i["category_level_name4"]
                        }
                    )
                except Exception as e:
                    if i["category_level_name4"] is None:
                        i["category_level_name4"] = ''
                    else:
                        i["category_level_name4"] = i["category_level_name4"]
                    output.append({
                        "insert_fail": str(e),
                        "seda_category_id": i["id"],
                        "category": i["category_level_name1"] + "," + i["category_level_name2"] + "," + i[
                            "category_level_name3"] + "," + i["category_level_name4"]
                    })
                    return output
            else:
                receiver_connection_error.append({
                    "Error": "Receiver Connection Lost"
                })
                print("---------- >> Receiver Transaction Failed << ----------")
    else:
        sender_connection_error.append({
            "Error": "Sender Connection Lost"
        })
        print("---------- >> Failed to Fetch List of Categories From SENDER Instance {} << ----------".format(
            sender_req.status_code))

    output.append({
        "sender_connection_error": sender_connection_error,
        "receiver_connection_error": receiver_connection_error,
        "failed_update_count": len(failed_update),
        "new_category_count": len(new_category),
        "failed_update": failed_update,
        "new_category": new_category
    })
    return output

    #             seda_acc_prod_category_api = f"{SEDA_API}/category/retrieve/{int(row[0])}"  # This API should be of ACC or PROD
    #             seda_acc_prod_request = requests.get(seda_acc_prod_category_api)
    #             if seda_acc_prod_request.status_code == 200:
    #                 seda_category_update_api = f"{SEDA_API}/category/update"  # This API should be of ACC or PROD
    #                 body = {
    #                     "id": int(category_data["id"]),
    #                     "category_level_name1": category_data["category_level_name1"],
    #                     "category_level_name2": category_data["category_level_name2"],
    #                     "category_level_name3": category_data["category_level_name3"],
    #                     "category_level_name4": category_data["category_level_name4"],
    #                     "category_is_public": category_data["is_public"],
    #                     "category_is_active": category_data["is_active"],
    #                     "category_code": "NoUpdates",  # If it is NoUpdates Then do not update AI code.
    #                     "english_translation": {
    #                         "category1": category_data["extra_properties"]["EN"]["category1"],
    #                         "category2": category_data["extra_properties"]["EN"]["category2"],
    #                         "category3": category_data["extra_properties"]["EN"]["category3"],
    #                         "category4": category_data["extra_properties"]["EN"]["category4"]
    #                     },
    #                     "department": category_data["departments"][0]
    #                 }
    #                 seda_category_update_request = requests.post(seda_category_update_api,
    #                                                              json=body)  # This Call going to ACC or PROD
    #                 if seda_category_update_request.status_code == 200:
    #                     print("---------- >> Updated Category ID: {} << ----------".format(body["id"]))
    #                 else:
    #                     print("---------- >> Failed to Update Category ID: {} << ----------".format(body["id"]))
    #             else:
    #                 """
    #                 If ID not Found it will create new ID using Postgres Query
    #                 """
    #                 postgres_insert_query = """INSERT INTO signals_category (id, name, handling, parent_id, slug, is_active, description, handling_message, category_level_name1, category_level_name2, category_level_name3, category_level_name4, city_id, country_id, filter_label, is_public, extra_properties)
    #                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
    #                 record_to_insert = (
    #                     int(category_data["id"]), 'Afval', 'REST', None, 'demo', category_data["is_active"], None, None,
    #                     category_data["category_level_name1"], category_data["category_level_name2"],
    #                     category_data["category_level_name3"], category_data["category_level_name4"], None, 1,
    #                     'Cat1-Cat2-Cat3-Cat4', category_data["is_public"], category_data["extra_properties"])
    #                 cursor.execute(postgres_insert_query, record_to_insert)
    #                 connection.commit()
    #         else:
    #             print("---------- >> Request to DEV has Failed << ----------")


def Upload_Backup(updated_by, receiver_url, receiver):
    global file_name
    database_connection_error = []
    output = []
    receiver_connection_error = []

    if receiver == "ACC":
        retrive_category_api = "https://seda-dev.mycleancity.nl/signals/v1/public/category/retrieve"
        update_category_api = "https://seda-dev.mycleancity.nl/signals/v1/public/category/update"

    elif receiver == "PROD":
        retrive_category_api = "https://seda.mycleancity.nl/signals/v1/public/category/retrieve"
        update_category_api = "https://seda.mycleancity.nl/signals/v1/public/category/update"
    else:
        output.append(
            {
                "Error": "Please Use ACC or PROD for receiver"
            }
        )
        return output
    # Make Sure You have Port Forwarded for Receiver Instance Database (SEDA Backend DB)
    try:
        connection = psycopg2.connect(user="signals",
                                      password="insecure",
                                      host="localhost",
                                      port="5409",  # 5409
                                      database="signals_1")
        cursor = connection.cursor()
    except OperationalError as err:
        database_connection_error.append({
            "Error": "Connection Lost",
            "info": str(err)
        })
        output.append({
            "database_connection_error": database_connection_error,
        })
        return output

    current_id_list = []
    backup_id_list = []
    failed_update = []
    receiver_req = requests.get(receiver_url)
    if receiver_req.status_code == 200:
        receiver_data = receiver_req.json()
        for j in receiver_data:
            current_id_list.append(int(j["id"]))

        query = Upload_Backup_File.objects.all()
        for i in query:
            file_name = ntpath.basename(str(i.file))
        with open('media/acc_prod_category_backup/{}'.format(file_name), 'r') as read_obj:
            # pass the file object to reader() to get the reader object
            next(read_obj)  # Skip the header row.
            csv_reader = reader(read_obj)
            # Iterate over each row in the csv using reader object
            for row in csv_reader:
                if row[11] == '':
                    filter_label = row[8] + "-" + row[9] + "-" + row[10]
                else:
                    filter_label = row[8] + "-" + row[9] + "-" + row[10] + "-" + row[11]
                try:
                    postgres_update_query = f"""UPDATE signals_category SET is_active=true, category_level_name1='{row[8]}', category_level_name2='{row[9]}', category_level_name3='{row[10]}', 
                    category_level_name4='{row[11]}', filter_label='{filter_label}', is_public=true, extra_properties='{row[16]}' WHERE id= {int(row[0])};"""
                    cursor.execute(postgres_update_query)
                    connection.commit()
                except Exception as e:
                    output.append({
                        "update_query_error": str(e),
                        "seda_category_id": int(row[0])
                    })
                    return output
            csv_reader = reader(read_obj)
            for row in csv_reader:
                # row variable is a list that represents a row in csv
                try:
                    backup_id_list.append(int(row[0]))
                except Exception as e:
                    output.append({
                        "csv_error": str(e)
                    })
            unique_id_list = list(set(backup_id_list) ^ set(current_id_list))
            # ID which are created new Will be set to Inactive
            # for k in unique_id_list:
            #     body = {
            #         "id": k["id"],
            #         "category_level_name1": "",
            #         "category_level_name2": "",
            #         "category_level_name3": "",
            #         "category_level_name4": "",
            #         "category_is_public": False,
            #         "category_is_active": "",
            #         "category_code": "NoUpdates",  # If it is NoUpdates Then do not update AI code.
            #         "extra_properties_department": "",
            #         "english_translation": {
            #             "category1": "",
            #             "category2": "",
            #             "category3": "",
            #             "category4": ""
            #         },
            #         "department": ""
            #     }
            # update_req = requests.post("{}".format(update_category_api, json=body))
            # if update_req.status_code == 200:
            #     print("---------- >> Updated Category ID {} << ----------".format(i["id"]))
            # else:
            #     failed_update.append(
            #         {
            #             "seda_id": i["id"],
            #             "category": i["category_level_name1"] + "," + i["category_level_name2"] + "," + i[
            #                 "category_level_name3"] + "," + i["category_level_name4"]
            #         }
            #     )
            # Next Steps
            provide_update_list = list(
                set(unique_id_list + backup_id_list) - (set(unique_id_list) ^ set(backup_id_list)))
            print(provide_update_list)


    else:
        receiver_connection_error.append({
            "Error": "Receiver Connection Lost",
            "status": receiver_req.status_code
        })
        print("---------- >> Failed to Fetch List of Categories From SENDER Instance {} << ----------".format(
            receiver_req.status_code))
    output.append({
        "database_connection_error": database_connection_error,
        "failed_update_count": len(failed_update),
        "failed_update": failed_update,
        "receiver_connection_error": receiver_connection_error
    })
    return output
