def name_cleaner(names:list[str]) -> list[str]: 
    new_names = [name.split('/')[-1].split('.')[0] for name in names]
    return new_names