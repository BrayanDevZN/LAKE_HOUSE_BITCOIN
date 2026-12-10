from script.etl.extract import Extract

instance = Extract()
df = instance.get_external()
print(df)