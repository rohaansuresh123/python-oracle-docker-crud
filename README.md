# Python Docker Image – Oracle Database CRUD Integration

## 1. Project Overview

This project demonstrates how to build a custom Python Docker image using an official Python base image and execute database CRUD (Create, Read, Update, Delete) operations against an Oracle Database running in a separate Docker container.

The Python application runs inside its own Docker container and communicates with Oracle through a shared Docker network.

### Objectives

- Use the official Python Docker image as the base image.
- Build a custom Docker image containing the Python application source code.
- Install the Oracle Python database driver.
- Connect the Python application container to the Oracle Database container.
- Execute and verify CRUD operations against Oracle.
- Demonstrate communication between two Docker containers.

## 2. Architecture

```text
                 Docker Host
                      |
          bob-cdc-network (Bridge)
                      |
          +-----------+-----------+
          |                       |
          v                       v
  Python Application        Oracle Database
  Container                 Container
          |                       |
  Custom Image              Oracle Free 26ai
  python-oracle-crud:v1     oracle-free
          |                       |
  Python 3.12               Port 1521
  python-oracledb           Service: freepdb1
          |                       |
          +------ CRUD ----------+
                  Operations
                      |
                PRACTICE Schema
                      |
          PYTHON_DOCKER_EMPLOYEES
```

## 3. Technology Stack

| Component | Technology |
|---|---|
| Base image | python:3.12-slim |
| Application language | Python 3.12 |
| Container platform | Docker |
| Database | Oracle AI Database 26ai Free |
| Python database driver | python-oracledb |
| Database connection | Oracle Thin mode |
| Docker network | bob-cdc-network |
| Database schema | PRACTICE |

## 4. Project Structure

```text
python-oracle-docker/
│
├── Dockerfile
├── requirements.txt
├── app.py
├── .dockerignore
└── .env
```

### File descriptions

- **Dockerfile:** Defines the custom Python Docker image.
- **requirements.txt:** Contains Python dependencies.
- **app.py:** Implements Oracle connectivity and CRUD operations.
- **.dockerignore:** Excludes unnecessary and sensitive files from the Docker build context.
- **.env:** Stores Oracle connection configuration and credentials.

## 5. Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py .

RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

USER appuser

CMD ["python", "-u", "app.py"]
```

### Dockerfile explanation

1. Uses the official Python 3.12 slim image.
2. Sets `/app` as the working directory.
3. Installs dependencies from requirements.txt.
4. Copies the Python application source code into the image.
5. Creates a non-root application user.
6. Runs the application as `appuser`.

## 6. Python Dependencies

The requirements.txt file contains:

```text
oracledb
```

The `python-oracledb` driver connects to Oracle using Thin mode, so Oracle Instant Client is not required.

## 7. Oracle Database Configuration

The project uses an existing Oracle Database Docker container.

| Configuration | Value |
|---|---|
| Container name | oracle-free |
| Database service | freepdb1 |
| Port | 1521 |
| Schema | PRACTICE |
| Network | bob-cdc-network |

The application uses environment variables for its connection configuration.

Example `.env` structure:

```text
ORACLE_USER=PRACTICE
ORACLE_PASSWORD=<your-password>
ORACLE_HOST=oracle-free
ORACLE_PORT=1521
ORACLE_SERVICE=freepdb1
```

The actual `.env` file must not be committed to source control or copied into the Docker image.

## 8. Build the Custom Docker Image

Navigate to the project directory:

```bash
cd ~/DIRECTORIES/python-oracle-docker
```

Build the image:

```bash
sudo docker build -t python-oracle-crud:v1 .
```

Verify the image:

```bash
sudo docker images python-oracle-crud
```

## 9. Start the Oracle Database Container

```bash
sudo docker start oracle-free
```

Verify the container:

```bash
sudo docker ps --filter name=oracle-free
```

## 10. Execute the Python Application Container

Run the custom image on the shared Docker network:

```bash
sudo docker run --rm \
  --name python-oracle-crud \
  --network bob-cdc-network \
  --env-file .env \
  python-oracle-crud:v1
```

The application connects to Oracle, executes its CRUD workflows, displays database records, and closes the connection.

The application container is removed automatically after execution because `--rm` is specified.

## 11. CRUD Operations

### Employee CRUD

The application creates and manages the following Oracle table:

`PYTHON_DOCKER_EMPLOYEES`

| Column | Data type |
|---|---|
| EMPLOYEE_ID | NUMBER PRIMARY KEY |
| EMPLOYEE_NAME | VARCHAR2(100) NOT NULL |
| DEPARTMENT | VARCHAR2(100) |
| SALARY | NUMBER(12,2) |

The application demonstrates all four CRUD operations using two employee records.

**CREATE**

Two employee records are inserted using parameterized SQL INSERT statements and bind variables.

| Employee ID | Employee Name | Department | Salary |
|---|---|---|---:|
| 1001 | Arun Kumar | Engineering | 45000 |
| 1002 | Arun | Engineering Tech | 450002 |

Both INSERT operations are committed together after successful execution.

**READ**

Retrieves all employee records ordered by `EMPLOYEE_ID` and displays them.

**UPDATE**

Updates the department and salary independently for each employee:

- Employee 1001: Platform Engineering, 55000
- Employee 1002: Technology, 60000

**DELETE**

Deletes both demonstration records independently using their employee IDs.

A final READ verifies that no employee records remain.

### Additional Student CRUD

The application also demonstrates CRUD operations against the existing Oracle `STUDENTS` table.

| Column | Data type |
|---|---|
| ID | NUMBER |
| NAME | VARCHAR2(100) |

The application uses the following demonstration record:

- Student ID: `1002`
- Initial name: `Arun Kumar`
- Updated name: `Arun Kumar Updated`

The Student CREATE operation uses a parameterized MERGE statement to insert the demonstration record only when that ID does not already exist.

The application then reads, updates, and deletes the demonstration record.

The original student record `(1, 'Rohaan')` is preserved throughout the demonstration.

## 12. Database Verification

Connect to Oracle through SQL Developer or SQL*Plus using the `PRACTICE` schema.

Execute:

```sql
SELECT EMPLOYEE_ID, EMPLOYEE_NAME, DEPARTMENT, SALARY
FROM PYTHON_DOCKER_EMPLOYEES
ORDER BY EMPLOYEE_ID;

SELECT ID, NAME
FROM STUDENTS
ORDER BY ID;
```

### Expected final database state

After successful application execution:

| Table | Expected records |
|---|---|
| PYTHON_DOCKER_EMPLOYEES | 0 |
| STUDENTS | 1 |

The employee demonstration records (1001 and 1002) are deleted.

The student demonstration record (1002) is deleted, while the original student record remains:

```text
(1, 'Rohaan')
```

The final database state was independently verified using SQL*Plus.

## 13. Security and Best Practices

- Credentials are maintained outside the application source code.
- `.env` is excluded from the Docker build context.
- `.env` has restricted file permissions (`600`).
- The application runs using a non-root Linux user.
- SQL operations use bind variables.
- Database transactions are committed after successful operations.
- Exceptions trigger rollback handling.
- Database connections are closed in the `finally` block.

## 14. Validation Results

The implementation has been executed and verified.

| Validation | Result |
|---|---|
| Custom Docker image build | Successful |
| Python application packaged in image | Verified |
| Oracle container connectivity | Successful |
| Database identity verification | Successful |
| Employee CREATE | Successful |
| Employee READ | Successful |
| Employee UPDATE | Successful |
| Employee DELETE | Successful |
| Student CREATE | Successful |
| Student READ | Successful |
| Student UPDATE | Successful |
| Student DELETE | Successful |
| Direct Oracle database verification | Successful |

## 15. Conclusion

This project demonstrates the development of a custom Python Docker image from application source code and its integration with an independently running Oracle Database Docker container.

The Python application successfully connects to Oracle through Docker networking and performs database CRUD operations.

The implementation demonstrates container image creation, application packaging, environment-based configuration, database connectivity, and database transaction handling.
