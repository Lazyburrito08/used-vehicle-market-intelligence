-- MotorScope: SQLite queries. All prices are historical asking prices in USD.
-- 1) Overall sample count and mean (median query below).
SELECT COUNT(*) AS listings, ROUND(AVG(price),2) AS mean_asking_price,
       ROUND(AVG(mileage),0) AS mean_odometer_miles FROM listings;

-- 2) Median asking price by manufacturer, with minimum sample size.
WITH ranked AS (
 SELECT manufacturer, price, ROW_NUMBER() OVER(PARTITION BY manufacturer ORDER BY price) rn,
 COUNT(*) OVER(PARTITION BY manufacturer) n FROM listings
)
SELECT manufacturer, MAX(n) AS listings, ROUND(AVG(price),2) AS median_price
FROM ranked WHERE rn IN ((n+1)/2,(n+2)/2) GROUP BY manufacturer
HAVING MAX(n)>=20 ORDER BY median_price DESC;

-- 3) Median by mileage band. Compare similar vehicle types/ages where possible.
WITH ranked AS (
 SELECT mileage_band, price, ROW_NUMBER() OVER(PARTITION BY mileage_band ORDER BY price) rn,
 COUNT(*) OVER(PARTITION BY mileage_band) n FROM listings
)
SELECT mileage_band, MAX(n) AS listings, AVG(price) AS median_price
FROM ranked WHERE rn IN ((n+1)/2,(n+2)/2) GROUP BY mileage_band ORDER BY median_price DESC;

-- 4) State volume and median price, not sales volume.
WITH ranked AS (
 SELECT state, price, ROW_NUMBER() OVER(PARTITION BY state ORDER BY price) rn,
 COUNT(*) OVER(PARTITION BY state) n FROM listings
)
SELECT state, MAX(n) AS listings, AVG(price) AS median_price
FROM ranked WHERE rn IN ((n+1)/2,(n+2)/2) GROUP BY state HAVING MAX(n)>=20 ORDER BY listings DESC;

-- 5) Like-for-like peer groups (no claim of undervaluation).
WITH ranked AS (
 SELECT manufacturer,body_type,age_band,mileage_band,condition,price,
 ROW_NUMBER() OVER(PARTITION BY manufacturer,body_type,age_band,mileage_band,condition ORDER BY price) rn,
 COUNT(*) OVER(PARTITION BY manufacturer,body_type,age_band,mileage_band,condition) n
 FROM listings
)
SELECT manufacturer,body_type,age_band,mileage_band,condition,MAX(n) AS listings,AVG(price) AS median_price
FROM ranked WHERE rn IN ((n+1)/2,(n+2)/2)
GROUP BY manufacturer,body_type,age_band,mileage_band,condition HAVING MAX(n)>=30
ORDER BY listings DESC;
