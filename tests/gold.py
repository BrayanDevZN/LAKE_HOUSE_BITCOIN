from script.etl.gold import Gold 
instance = Gold() 
df = instance.get_data()
print(df)