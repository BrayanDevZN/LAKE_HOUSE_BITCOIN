from script.etl.manage import ManageData
instance = ManageData()

layers = ["gold", "silver", "bronze"]
for layer in layers:
    df = instance.execute_layer(layer=layer)
    print(df)




df = instance.pipeline()
print(df)