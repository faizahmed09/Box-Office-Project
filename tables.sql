CREATE DATABASE boxoffice;

USE boxoffice;


CREATE TABLE user (

   email_address VARCHAR(50) PRIMARY KEY,

   user_name VARCHAR(50) NOT NULL,

   mobile_number BIGINT UNIQUE NOT NULL,

   date_of_birth DATE NOT NULL,

   password VARCHAR(100) NOT NULL,

   security_question VARCHAR(100) NOT NULL,

   security_answer VARCHAR(100) NOT NULL,

   role ENUM('admin','tech_admin','user') DEFAULT 'user'

);



 

CREATE TABLE movie (

   movie_name VARCHAR(50) PRIMARY KEY,

   language ENUM('English','Hindi','Kannada','Tamil','Telugu','Malayalam') NOT NULL,

   category ENUM('Comedy','Action','Horror') NOT NULL,

   release_date DATE NOT NULL

);



 

CREATE TABLE theater (

   theater_name VARCHAR(50) PRIMARY KEY,

   owner_email VARCHAR(50),

   show_time VARCHAR(100) DEFAULT '10AM to 1PM,2PM to 5PM,6PM to 9PM',

   seat_capacity INT NOT NULL,

   price_per_ticket FLOAT NOT NULL,

   FOREIGN KEY (owner_email) REFERENCES user(email_address)

);



 

CREATE TABLE schedule (

   schedule_id INT AUTO_INCREMENT PRIMARY KEY,

   theater_name VARCHAR(50),

   movie_name VARCHAR(50),

   start_date DATE NOT NULL,

   end_date DATE NOT NULL,

   FOREIGN KEY (theater_name) REFERENCES theater(theater_name),

   FOREIGN KEY (movie_name) REFERENCES movie(movie_name)

);



 

CREATE TABLE booking (

   booking_id INT AUTO_INCREMENT PRIMARY KEY,

   email_address VARCHAR(50),

   movie_name VARCHAR(50),

   theater_name VARCHAR(50),

   date_of_booking DATE NOT NULL,

   time_of_booking VARCHAR(30) NOT NULL,

   no_of_tickets_required INT NOT NULL,

   total_amount FLOAT DEFAULT 0,

   status ENUM('Booked','Canceled') DEFAULT 'Booked',

   FOREIGN KEY (email_address) REFERENCES user(email_address),

   FOREIGN KEY (movie_name) REFERENCES movie(movie_name),

   FOREIGN KEY (theater_name) REFERENCES theater(theater_name)

);



 

INSERT INTO user VALUES

('rahul123@gmail.com','Rahul Singh',9876543210,'2000-05-10','Rahul@1234','Your pet name?','Tommy','user'),

('admin01@gmail.com','Admin User',9123456780,'1995-02-20','Admin@999','Your birth city?','Delhi','admin'),

('techguy@gmail.com','Tech Guy',9988776655,'1998-08-15','Tech@5678','Favorite color?','Blue','tech_admin'),

('neha.sharma@gmail.com','Neha Sharma',9876501234,'2001-11-25','Neha@9012','Your school name?','DAV','user');



 

INSERT INTO movie VALUES

('KGF','Hindi','Action','2022-04-14'),

('Avengers','English','Action','2019-04-26'),

('Stree','Hindi','Horror','2018-08-31');



 

INSERT INTO theater (theater_name, owner_email, seat_capacity, price_per_ticket) VALUES

('PVR Cinemas','rahul123@gmail.com',150,250),

('INOX','admin01@gmail.com',120,200),

('Cinepolis','techguy@gmail.com',100,180);



 

INSERT INTO schedule (theater_name, movie_name, start_date, end_date) VALUES

('PVR Cinemas','KGF','2026-04-01','2026-04-10'),

('INOX','Avengers','2026-04-05','2026-04-15'),

('Cinepolis','Stree','2026-04-08','2026-04-18');



 

INSERT INTO booking

(email_address, movie_name, theater_name, date_of_booking, time_of_booking, no_of_tickets_required, total_amount, status)

VALUES

('rahul123@gmail.com','KGF','PVR Cinemas','2026-04-02','10AM',2,500,'Booked'),

('admin01@gmail.com','Avengers','INOX','2026-04-06','2PM',3,600,'Booked'),

('neha.sharma@gmail.com','Stree','Cinepolis','2026-04-09','6PM',1,180,'Canceled');



 

SELECT * FROM user;

SELECT * FROM movie;

SELECT * FROM theater;

SELECT * FROM schedule;

SELECT * FROM booking;