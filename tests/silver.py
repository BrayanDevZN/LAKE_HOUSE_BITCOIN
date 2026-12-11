from script.etl.silver import Silver
instance = Silver()
df = instance.get_cleaned()
print(df)
print(df.info())