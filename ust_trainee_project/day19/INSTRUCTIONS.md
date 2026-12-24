# Day 19 – SQL DDL: how to do and run the assignments

No Python or Flask today. Everything is plain SQL, run in MySQL.

## 1. Setup (once)

1. Put the four `.sql` files in a folder called `day19`.
2. Check MySQL works. Open a terminal and run:
   ```
   mysql -u root -p
   ```
   (use your own user if your course gave you one, e.g. `trainee`). Type your password.
   You should see a `mysql>` prompt. Type `SELECT VERSION();` to confirm, then `exit`.
3. Your user must be allowed to create databases. If you get `Access denied`, use `root`
   or ask your trainer for the permission.

## 2. How to run a file

**Option A – command line (recommended).** Open a terminal **inside the `day19` folder**:

```
mysql -u root -p --table --force < assignment2_constraints.sql
```

* `--table` prints results as neat tables.
* `--force` keeps going after an error. Assignments 2 and 3 contain **deliberate** errors,
  so without `--force` the run would stop at the first one.
* On Windows use **Command Prompt**; PowerShell does not support the `<` symbol.

**Option B – MySQL Workbench.** File → Open SQL Script → choose the file. Run one statement
at a time: click inside it and press `Ctrl+Enter`. Do this for the deliberate-error statements
so you can see the error message appear in the Output panel.

## 3. What each file does

Every file starts from a clean slate (`DROP DATABASE IF EXISTS …`), so you can **re-run any
file at any time, in any order**, and it always works.

| File | Assignment | What it proves | Errors you should see |
|---|---|---|---|
| `assignment1_create.sql` | CREATE TABLE and types | Creates `authors` and `books`, DESCRIBE, inserts 2 authors + 3 books | none |
| `assignment2_constraints.sql` | Constraints | NOT NULL, UNIQUE, CHECK, DEFAULT, each tested | **4** (on purpose) |
| `assignment3_foreignkeys.sql` | Foreign keys | FK with `ON DELETE RESTRICT`, bad insert and blocked delete | **2** (on purpose) |
| `assignment4_schema_design.sql` | ALTER, indexes, design | Part 1: ALTER + 2 indexes. Part 2: gym schema | none |

The `-- Output:` comments under each statement are the real results from running the file.
Your own output should look the same.

## 4. Reading the errors you will see

| Error | Meaning |
|---|---|
| `1062 Duplicate entry … for key 'books.isbn'` | UNIQUE blocked a repeated isbn |
| `1048 Column 'title' cannot be null` | NOT NULL blocked a missing value |
| `3819 Check constraint 'books_chk_1' is violated` | CHECK blocked an out-of-range year |
| `1452 Cannot add or update a child row` | FOREIGN KEY blocked a non-existent author_id |
| `1451 Cannot delete or update a parent row` | `ON DELETE RESTRICT` blocked deleting an author who still has books |

## 5. Checking your work yourself

After running a file, look inside the database:

```
mysql -u root -p
mysql> SHOW DATABASES;
mysql> USE library_practice;
mysql> SHOW TABLES;
mysql> DESCRIBE books;
mysql> SELECT * FROM books;
```

For Assignment 4 Part 2 use `USE gym_practice;` instead.

## 6. Things worth knowing

* **Gaps in ids are normal.** In Assignment 2 the new book gets id 3, not 2, because the
  rejected insert still used up id 2. `AUTO_INCREMENT` never reuses numbers.
* **MODIFY replaces the whole column definition.** In Assignment 4, `MODIFY COLUMN title
  VARCHAR(300) NOT NULL` repeats `NOT NULL` on purpose. Leaving it out would silently remove it.
* **Foreign keys create an index automatically.** Creating `idx_books_author_id` replaces it.
* The pasted outputs were produced on MySQL 8.0. The course uses 8.4; these messages are the
  same. If yours differ slightly (for example a constraint name), that is fine, just paste your own.
