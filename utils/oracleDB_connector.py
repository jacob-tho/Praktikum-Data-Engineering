# create mysql database connection and provide save/load fucntions
import oracledb

class DataBaseConnection:

    def __init__(self, username, password, host, port, sid):
        self.username = username
        self.password = password
        self.host = host
        self.port = port
        self.sid = sid
        self.connection = None

    def connect(self):
        #dsn = host, port, service name
        if not self.connection:
            self.connection = oracledb.connect(user=self.username, password=self.password, dsn = oracledb.makedsn(self.host, self.port, sid=self.sid))
            print("Connection established successfully!")
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
            print("Connection closed successfully!")


def describe_table(cursor, table_name):
    """
    Can be ignored by now. Still in MySQL Dialect
    """
    query = f"SELECT column_name, data_type, data_length FROM all_tab_columns WHERE table_name = UPPER(:table_name)"
    cursor.execute(query, {"table_name": table_name})
    print(f"Structure of the table '{table_name}':")
    for column_name, data_type, data_length in cursor:
        print(f"- {column_name}: {data_type} ({data_length})")
    cursor.close()



def insertion(df, columns_df:list, table_name: str, columns_db:list, cursor):
    """
    Problems: PK-Constraints force Unique and Not-Null Values
    Very slow, because every single record has to be checked
    """
    df = df[columns_df].drop_duplicates()
    #Avoiding Unique Constraint Error
    if df.shape[1] != len(columns_db):
        print("Number of Columns in DataFrame is unequal to number of selected DB columns")
        return None

    placeholders = ', '.join([f":{i+1}" for i in range(len(columns_db))])
    columns = ', '.join([f'"{col.upper()}"' for col in columns_db])
    table_name = f'"{table_name.upper()}"'

    query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    data_tuples = [tuple(row) for row in df.to_numpy()]

    for row in data_tuples:
        try:
            cursor.execute(query, row)
            cursor.connection.commit()
        except oracledb.IntegrityError as e:
            print(f"Skipped row because of {e}")
