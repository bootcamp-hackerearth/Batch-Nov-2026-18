create DATABASE IF NOT EXISTS day22_library;
USE day22_library;

create TABLE authors(
    author_id INT AUTO_INCREMENT PRIMARY KEY,
    author_name varchar(100) not null,
    country varchar(50)
);

create table books(
    book_id INT Auto_increment primary key,
    tittle varchar(150) not null,
    author_id int not null,
    published_year int,
    price decimal(8,2),

    constraint fk_book_author 
    foreign key(author_id)
    references authors(author_id)
);

INSERT INTO authors (author_name, country)
VALUES
('George Orwell', 'United Kingdom'),
('R. K. Narayan', 'India'),
('J. K. Rowling', 'United Kingdom');

INSERT INTO books (tittle, author_id, published_year, price)
VALUES
('1984', 1, 1949, 350.00),
('Animal Farm', 1, 1945, 250.00),
('Malgudi Days', 2, 1943, 300.00),
('Harry Potter', 3, 1997, 500.00);

SELECT * FROM authors;
SELECT * FROM books;