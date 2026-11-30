import pandas as pd
import numpy as np

dataset = pd.read_csv('edible_plants_dataset.csv')

# print(dataset.info())

# print(dataset.head)

# print(dataset.describe())

# look at info for only data types that are object
"""
summary = dataset.describe(include='object').T
print(summary.to_string())
"""

# exploring columns
# print(dataset['season'])

# exploring this data with the question of "How do we time edible plants to harvest at the same time?"
harvest_time_unclean = dataset.copy()
# print(harvest_time_unclean.describe())

# Dropping unwanted comlumns
harvest_time_unclean = harvest_time_unclean.drop(columns=["taxonomic_name", "water", "sunlight", "preferred_ph_lower","temperature_class", "preferred_ph_upper", "nutrients","soil", "nutritional_info","energy","sensitivities","description","requirements"]) 
print(harvest_time_unclean.info())

# can drop by dropping null values and copying to new table
# new_df = df.dropna()
# can drop without making a new table
# df.dropna(inplace = True)

#fill empty cells in a certain column
# df.fillna({"Calories": 130}, inplace=True)

# check for duplicate rows
print(f"Are there duplicates? {harvest_time_unclean.duplicated()}") # everything is false so no duplicates?

# remove duplicates
# df.drop_duplicates(inplace = True)



# Issues with data
"""
a lot of N/A in rows 85 - to 140

are we missing nutrient info because they don't have any nutrients? Which are the most nutrient dense plants?
not a necessary column

nutrients vs nutritional value (so few values)
keep nutrients and drop nutritional?


random x value instead of NA

'not applicable.' versus NA - considered the same

celsius, or convert to fahrenheit?

temperature growing has both values and ranges

range with no ending 

days_germination vs days_harvest are in the wrong data-types (and need to deal with ranges)

not including temperature growing because it has ranges mixed with integers and lots of null values - would be better for harvest time analysis

"""


# not applicable versus NA
harvest_time_unclean= harvest_time_unclean.replace("Not applicable.", pd.NA)
print(harvest_time_unclean.info())

print(harvest_time_unclean.tail(25))

# when converted "Not applicable." to NA, half of days_germination and days_harvest are null too, and they are very important
#let's drop down to the half that we have

# if harvest_time column "days_harvest" equals null and days_germination equals null, drop row
harvest_time_unclean = harvest_time_unclean.drop(columns=['season'])

harvest_time_unclean.dropna(
    subset=["days_harvest","days_germination"],
    how="all",
    inplace=True
)

print(harvest_time_unclean.info())

# Fix other specific errors

# find "continual" and replace
harvest_time_unclean['days_harvest'] = (
    harvest_time_unclean['days_harvest'].replace('continual', 60)
)

# find "x" and replace with null

harvest_time_unclean['days_harvest'] = (
    harvest_time_unclean['days_harvest'].replace('x', np.nan)
)



# alternative replace with index
#harvest_time_clean = harvest_time_unclean.replace('x', np.nan)
#print(f"Row with 'x': {harvest_time_unclean.iloc[65]}")


# Removes trailing hyphens 
harvest_time_unclean['days_harvest'] = (
    harvest_time_unclean['days_harvest']
    .astype(str)
    .str.strip()
    .str.rstrip('-')
    .str.strip()
)

# --------------------------------------------------------------
# exploring harvesting and growing day periods
# need to fix days_germination, days_harvest, temperature_growing, temperature_germination for ranges

# create new table 
harvest_time_clean = harvest_time_unclean.copy()

#pseudocode
# iterate through column 
# increment "total" counter for each row
# if days_germination contains range, increment "range" counter
# if days_harvest contains range, increment "range"

# counting number of ranges versus integers
total_rows = 0
harvest_range_counter = 0
germination_range_counter = 0

for row in harvest_time_clean.to_dict('records'):
    
    if '-' in str(row.get('days_germination', '')):
        germination_range_counter += 1
                  
    if '-' in str(row.get('days_harvest', '')):
        harvest_range_counter += 1
    
    total_rows += 1

print("Pre-cleaning")
print(f"Total rows: {total_rows}")
print(f"Number of germination rows with ranges: {germination_range_counter}")
print(f"Number of harvest rows with ranges: {harvest_range_counter}\n")

"""
Output
Total rows: 84
Number of germination rows with ranges: 6
Number of harvest rows with ranges: 69
"""

# Decision: let's keep days_germination as integers (convert 6 rows with mean value), and days_harvest as ranges, but take the mean from days_harvest

#---------------------------------------
# standadize days_germination - 6 rows of ranges need to be converted to integer (use mean)
extracted_range = harvest_time_clean['days_germination'].astype(str).str.extract(r'(\d+)\s*[-–—]\s*(\d+)')
germination_low = extracted_range[0].astype(float)
germination_high = extracted_range[1].astype(float)

# calculate the mean from the two ranges 
range_mean = np.round((germination_low + germination_high) / 2)
has_range = extracted_range[0].notna()


# if the row has a range, replace with range_mean or leave original value
# convert to float to deal with null values

harvest_time_clean['days_germination'] = np.where(
    has_range, 
    range_mean, 
    harvest_time_clean['days_germination']
).astype(float)

print(f"Harvest Time Unclean:\n {harvest_time_unclean.head(15)}")
print(f"Harvest Time Clean:\n {harvest_time_clean.head(15)}")


#---------------------------------------
# standardize days_harvest convert integer to range
# what is the average range from other ranges to make a prediction?

# extract the range and average 

days = harvest_time_clean['days_harvest'].astype('string')

bounds = days.str.extract(r'^\s*(\d+)\s*[-–—]\s*(\d+)\s*$')
bounds = bounds.astype(float)

range_widths = bounds[1] - bounds[0]
avg_range = range_widths.mean()

print(f"Average range width: {avg_range:.2f} days")

# create new range bounds, with integer as lower bound, and avg_range determining upper bound
is_single_int = days.str.fullmatch(r'\s*\d+\s*').fillna(False)

harvest_low = pd.to_numeric(days[is_single_int])
harvest_high = (harvest_low + avg_range).round().astype('Int64')

# replace integers with range
harvest_time_clean.loc[is_single_int, 'days_harvest'] = (
    harvest_low.astype('Int64').astype(str) + '-' + harvest_high.astype(str)
)
print(f"Harvest time clean: {harvest_time_clean.head(15)}")



# #---------------------------------------
# exploring temperature columns
total_rows = 0
temp_germ_range_counter = 0
temp_germ_null_counter = 0
temp_growing_range_counter = 0
temp_growing_null_counter = 0

for row in harvest_time_clean.to_dict('records'):
    
    if '-' in str(row.get('temperature_germination', '')):
        temp_germ_range_counter += 1
    elif pd.isna(row.get('temperature_germination', '')):
            temp_germ_null_counter += 1
                  
    if '-' in str(row.get('temperature_growing', '')):
        temp_growing_range_counter += 1
    elif pd.isna(row.get('temperature_growing', '')):
        temp_growing_null_counter += 1
    
    total_rows += 1
print("Post cleaning for temp_germination and temp_growing")
print(f"Total rows: {total_rows}\n")
print(f"Number of temp_germination rows with ranges: {temp_germ_range_counter}")
print(f"Number of temp_germination rows with null values: {temp_germ_null_counter}\n")
print(f"Number of temp_growing rows with ranges: {temp_growing_range_counter}")
print(f"Number of temp_growing rows with null values: {temp_growing_null_counter}\n")

#---------------------------------------
# standarize temperature_growing - convert to ranges (26 rows are null, 55 with ranges, 4 to fix)
# what is the average range from other ranges to make a prediction?

# extract the range and average 

temp = harvest_time_clean['temperature_growing'].astype('string').str.strip().str.rstrip('-')

temp_bounds = temp.str.extract(r'^\s*(\d+)\s*[-–—]\s*(\d+)\s*$')
temp_bounds = temp_bounds.astype(float)

temp_range_width = temp_bounds[1] - temp_bounds[0]
avg_temp_range = temp_range_width.mean()

print(f"Average range width: {avg_temp_range:.2f} days")

# create new range bounds, with integer as lower bound, and avg_range determining upper bound
is_int = temp.str.fullmatch(r'\s*\d+\s*').fillna(False)

temp_growing_low = pd.to_numeric(temp[is_int])
temp_growing_high = (temp_growing_low + avg_temp_range).round().astype('Int64')

# replace integers with range
harvest_time_clean.loc[is_int, 'temperature_growing'] = (
    temp_growing_low.astype('Int64').astype(str) + '-' + temp_growing_high.astype(str)
)
print(f"Harvest time clean: {harvest_time_clean.head(15)}")



#---------------------------------------
# standardize temperature_germination - convert 9 rows to integers
pulled_range = harvest_time_clean['temperature_germination'].astype(str).str.extract(r'(\d+)\s*[-–—]\s*(\d+)')
temp_low = extracted_range[0].astype(float)
temp_high = extracted_range[1].astype(float)

# calculate the mean from the two ranges 
pulled_range_mean = np.round((temp_low + temp_high) / 2)
with_range = pulled_range[0].notna()

# if the row has a range, replace with range_mean or leave original value
# convert to float to deal with null values

harvest_time_clean['temperature_germination'] = np.where(
    with_range, 
    pulled_range_mean, 
    harvest_time_clean['temperature_germination']
).astype(float)

print(f"Harvest Time Unclean:\n {harvest_time_unclean.head(15)}")
print(f"Harvest Time Clean:\n {harvest_time_clean.head(15)}\n")






#convert table to csv
#harvest_time_clean.to_csv('harvest_time_clean.csv', index=False)


#print(harvest_time_clean.info())

