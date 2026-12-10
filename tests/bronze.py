from script.etl.bronze import Bronze

instance = Bronze()
df = instance.get_external()
print(df)