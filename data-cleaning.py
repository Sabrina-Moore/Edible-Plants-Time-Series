import pandas as pd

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
harvest_time_unclean = harvest_time_unclean.drop(columns=["taxonomic_name", "water", "sunlight", "preferred_ph_lower","preferred_ph_upper", "nutrients","soil","temperature_germination","temperature_growing", "nutritional_info","energy","sensitivities","description","requirements"]) 
print(harvest_time_unclean.info())

# can drop by dropping null values and copying to new table
# new_df = df.dropna()
# can drop without making a new table
# df.dropna(inplace = True)

#fill empty cells in a certain column
# df.fillna({"Calories": 130}, inplace=True)

# check for duplicate rows
print(harvest_time_unclean.duplicated()) # everything is false so no duplicates?

# remove duplicates
# df.drop_duplicates(inplace = True)

# not applicable versus NA
harvest_time_unclean= harvest_time_unclean.replace("Not applicable.", pd.NA)
print(harvest_time_unclean.info())

print(harvest_time_unclean.tail(25))

# when converted "Not applicable." to NA, half of days_germination and days_harvest are null too, and they are very important
#let's drop down to the half that we have
# drop all null values

# if harvest_time column "season" equals null and days_germination_season equals null, drop row
harvest_time_unclean = harvest_time_unclean.drop(columns=['season'])

harvest_time_unclean.dropna(
    subset=["days_harvest","days_germination"],
    how="all",
    inplace=True
)

print(harvest_time_unclean.info())

# fix data (ranges) - determining average or max and replacing, data types - switch days_ to integers
# need to fix days_germination and days_harvest

# iterate through column 
# increment "total" counter for each row
# if days_germination contains range, increment "range" counter
# if days_harvest contains range, increment "range"

"""
total_rows = 0
harvest_range_counter = 0
germination_range_counter = 0

for row in harvest_time_unclean:
    
    if '-' in str(row.get('days_germination', '')):
        germination_range_counter += 1
            
    if '-' in str(row.get('days_harvest', '')):
        harvest_range_counter += 1

"""


# find and replace x with null (then drop?)










