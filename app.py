import os
import logging

import oracledb


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def get_connection():
    return oracledb.connect(
        user=os.environ["ORACLE_USER"],
        password=os.environ["ORACLE_PASSWORD"],
        host=os.environ.get("ORACLE_HOST", "oracle-free"),
        port=int(os.environ.get("ORACLE_PORT", "1521")),
        service_name=os.environ.get("ORACLE_SERVICE", "freepdb1"),
    )


def create_table(connection):
    with connection.cursor() as cursor:
        try:
            cursor.execute("""
                CREATE TABLE PYTHON_DOCKER_EMPLOYEES (
                    EMPLOYEE_ID NUMBER PRIMARY KEY,
                    EMPLOYEE_NAME VARCHAR2(100) NOT NULL,
                    DEPARTMENT VARCHAR2(100),
                    SALARY NUMBER(12, 2)
                )
            """)
            connection.commit()
            logger.info("Employee table created.")
        except oracledb.DatabaseError as exc:
            error = exc.args[0]

            if error.code == 955:
                logger.info("Employee table already exists.")
            else:
                raise




def create_employee(connection, employee_id, employee_name, department, salary):
    with connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO PYTHON_DOCKER_EMPLOYEES (
                EMPLOYEE_ID,
                EMPLOYEE_NAME,
                DEPARTMENT,
                SALARY
            )
            VALUES (
                :employee_id,
                :employee_name,
                :department,
                :salary
            )
        """, {
            "employee_id": employee_id,
            "employee_name": employee_name,
            "department": department,
            "salary": salary,
        })

        logger.info("CREATE prepared for Employee ID: %s", employee_id)


def read_employees(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT EMPLOYEE_ID, EMPLOYEE_NAME, DEPARTMENT, SALARY
            FROM PYTHON_DOCKER_EMPLOYEES
            ORDER BY EMPLOYEE_ID
        """)

        rows = cursor.fetchall()

        print("\n========== EMPLOYEE RECORDS ==========")

        for row in rows:
            print(row)

        logger.info("READ completed. Rows: %s", len(rows))


def update_employee(connection, employee_id, department, salary):
    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE PYTHON_DOCKER_EMPLOYEES
            SET DEPARTMENT = :department,
                SALARY = :salary
            WHERE EMPLOYEE_ID = :employee_id
        """, {
            "department": department,
            "salary": salary,
            "employee_id": employee_id,
        })

        connection.commit()
        logger.info(
            "UPDATE completed for Employee ID: %s. Rows: %s",
            employee_id,
            cursor.rowcount
        )


def delete_employee(connection, employee_id):
    with connection.cursor() as cursor:
        cursor.execute("""
            DELETE FROM PYTHON_DOCKER_EMPLOYEES
            WHERE EMPLOYEE_ID = :employee_id
        """, {"employee_id": employee_id})

        connection.commit()
        logger.info(
            "DELETE completed for Employee ID: %s. Rows: %s",
            employee_id,
            cursor.rowcount
        )




def create_student(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            MERGE INTO STUDENTS target
            USING (
                SELECT :student_id AS id,
                       :student_name AS name
                FROM dual
            ) source
            ON (target.ID = source.id)
            WHEN NOT MATCHED THEN
                INSERT (ID, NAME)
                VALUES (source.id, source.name)
        """, {
            "student_id": 1002,
            "student_name": "Arun Kumar",
        })

        connection.commit()
        logger.info("STUDENT CREATE operation completed.")


def read_students(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT ID, NAME
            FROM STUDENTS
            ORDER BY ID
        """)

        rows = cursor.fetchall()

        print("\n========== STUDENT RECORDS ==========")

        for row in rows:
            print(row)

        logger.info("STUDENT READ completed. Rows: %s", len(rows))


def update_student(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            UPDATE STUDENTS
            SET NAME = :student_name
            WHERE ID = :student_id
        """, {
            "student_name": "Arun Kumar Updated",
            "student_id": 1002,
        })

        connection.commit()
        logger.info(
            "STUDENT UPDATE completed. Rows: %s",
            cursor.rowcount
        )


def delete_student(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            DELETE FROM STUDENTS
            WHERE ID = :student_id
        """, {"student_id": 1002})

        connection.commit()
        logger.info(
            "STUDENT DELETE completed. Rows: %s",
            cursor.rowcount
        )




def main():
    connection = None

    try:
        connection = get_connection()
        logger.info("Connected to Oracle Database.")

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT USER,
                       SYS_CONTEXT('USERENV', 'SERVICE_NAME')
                FROM dual
            """)
            logger.info("Database identity: %s", cursor.fetchone())

        # EMPLOYEE CRUD
        logger.info("========== EMPLOYEE CRUD ==========")

        create_table(connection)

        # CREATE TWO EMPLOYEES
        create_employee(
            connection, 1001, "Arun Kumar", "Engineering", 45000
        )

        create_employee(
            connection, 1002, "Arun", "Engineering Tech", 450002
        )

        connection.commit()
        logger.info("Both employee records committed successfully.")

        # READ ALL EMPLOYEES
        read_employees(connection)

        # UPDATE EMPLOYEE 1001
        update_employee(
            connection, 1001, "Platform Engineering", 55000
        )

        # UPDATE EMPLOYEE 1002
        update_employee(
            connection, 1002, "Technology", 60000
        )

        # READ UPDATED EMPLOYEES
        read_employees(connection)

        # DELETE EMPLOYEE 1001
        delete_employee(connection, 1001)

        # DELETE EMPLOYEE 1002
        delete_employee(connection, 1002)

        # FINAL READ
        read_employees(connection)


        # STUDENT CRUD
        logger.info("========== STUDENT CRUD ==========")

        create_student(connection)
        read_students(connection)
        update_student(connection)
        read_students(connection)
        delete_student(connection)
        read_students(connection)

        logger.info("All CRUD operations completed successfully.")

    except Exception:
        if connection is not None:
            connection.rollback()

        logger.exception("CRUD demonstration failed.")
        raise

    finally:
        if connection is not None:
            connection.close()
            logger.info("Oracle connection closed.")


if __name__ == "__main__":
    main()
