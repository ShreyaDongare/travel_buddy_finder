-- Demo data. Every demo user's password is:  password123
USE tbf_db;

INSERT INTO users (full_name,username,email,password_hash,age,gender,phone,country,city,bio,verified) VALUES
('Alex Rivera',  'alexr',   'alex@example.com',   'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',26,'Male',  '+1-555-0101','USA','New York','Adventure seeker and photography lover. Climbed 12 peaks!',1),
('Priya Sharma', 'priyas',  'priya@example.com',  'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',28,'Female','+91-9876543210','India','Mumbai','Cultural traveler and street-food addict. 20+ countries.',1),
('Luca Bianchi', 'lucab',   'luca@example.com',   'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',31,'Male',  '+39-333-1234567','Italy','Milan','Slow traveler, espresso snob, history nerd.',1),
('Sara Kim',     'sarak',   'sara@example.com',   'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',24,'Female','+82-10-9876-5432','South Korea','Seoul','Budget backpacker exploring the world on a shoestring.',1),
('Marcus Chen',  'marcusc', 'marcus@example.com', 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',33,'Male',  '+1-555-0202','USA','San Francisco','Digital nomad and foodie. Work anywhere, eat everything.',1),
('Amira Hassan', 'amirah',  'amira@example.com',  'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',29,'Female','+20-100-1234567','Egypt','Cairo','Solo traveler breaking stereotypes one trip at a time.',1),
('Diego Morales','diegom',  'diego@example.com',  'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',27,'Male',  '+52-55-1234-5678','Mexico','Mexico City','Salsa dancer meets world explorer.',1),
('Yuki Tanaka',  'yukit',   'yuki@example.com',   'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e94f',25,'Female','+81-90-1234-5678','Japan','Tokyo','Nature lover chasing waterfalls and temple bells.',1);

INSERT INTO travel_profiles
(user_id,destination_country,destination_city,travel_date_from,travel_date_to,budget_min,budget_max,
 travel_style,accommodation_pref,group_size_max,travel_pace,diet_pref,smoking_pref,alcohol_pref,experience_level,languages_spoken,trip_purpose)
VALUES
(1,'Indonesia','Bali','2027-06-01','2027-06-20',1000,2500,'adventure','hostel',3,'moderate','any','no','occasionally','intermediate','English,Spanish','vacation'),
(2,'Japan','Tokyo','2027-07-10','2027-07-30',2000,4000,'cultural','hotel',2,'moderate','vegetarian','no','no','intermediate','English,Hindi','vacation'),
(3,'Indonesia','Bali','2027-06-05','2027-06-25',1500,3000,'leisure','airbnb',2,'slow','any','no','yes','expert','English,Italian','vacation'),
(4,'Japan','Tokyo','2027-07-15','2027-08-05',800,1800,'backpacking','hostel',4,'fast','any','no','yes','beginner','English,Korean','vacation'),
(5,'Indonesia','Bali','2027-06-10','2027-06-28',1200,2800,'leisure','airbnb',3,'moderate','any','occasionally','yes','expert','English,Mandarin','workation'),
(6,'Morocco','Marrakech','2027-08-01','2027-08-18',900,2000,'cultural','guesthouse',2,'slow','halal','no','no','intermediate','English,Arabic,French','vacation'),
(7,'Mexico','Oaxaca','2027-09-05','2027-09-22',700,1500,'cultural','airbnb',3,'moderate','any','occasionally','yes','intermediate','English,Spanish','vacation'),
(8,'Nepal','Kathmandu','2027-10-01','2027-10-21',600,1400,'adventure','guesthouse',2,'moderate','vegetarian','no','no','expert','English,Japanese','spiritual');

INSERT INTO user_interests (user_id,interest,strength) VALUES
(1,'hiking',9),(1,'photography',8),(1,'surfing',7),(1,'yoga',5),(1,'beaches',8),
(2,'food',10),(2,'shopping',7),(2,'museums',9),(2,'anime',6),(2,'photography',8),
(3,'food',9),(3,'history',10),(3,'beaches',7),(3,'photography',8),(3,'yoga',6),
(4,'food',8),(4,'anime',10),(4,'shopping',8),(4,'nightlife',7),(4,'museums',6),
(5,'food',9),(5,'beaches',8),(5,'yoga',7),(5,'photography',9),(5,'nightlife',6),
(6,'history',9),(6,'food',8),(6,'art',9),(6,'music',7),(6,'photography',8),
(7,'food',10),(7,'music',9),(7,'art',8),(7,'dancing',9),(7,'history',7),
(8,'hiking',10),(8,'meditation',9),(8,'photography',8),(8,'wildlife',7),(8,'yoga',8);

INSERT INTO interest_categories (name,icon,color) VALUES
('Adventure','🏔️','terracotta'),('Food & Cuisine','🍜','amber'),('Photography','📷','ocean'),
('Culture','🏛️','purple'),('Nightlife','🎉','pink'),('Wellness','🧘','leaf'),
('Water Sports','🏄','blue'),('Wildlife','🦁','green'),('Shopping','🛍️','coral'),('Music','🎵','violet');

INSERT INTO destinations (country,city,continent,visa_ease,popularity) VALUES
('Indonesia','Bali','Asia','easy',95),('Japan','Tokyo','Asia','moderate',98),
('Morocco','Marrakech','Africa','easy',85),('Mexico','Oaxaca','Americas','easy',80),
('Nepal','Kathmandu','Asia','easy',78),('Thailand','Bangkok','Asia','easy',92),
('Portugal','Lisbon','Europe','easy',88),('Peru','Cusco','Americas','easy',76);
