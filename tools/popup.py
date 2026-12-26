# The "Find out more" pop-up on each app's page lists every feature from the app's card (plenty-fdroid tools/apps.py).
# How the pop-up's full list is grouped: the first pattern that matches a feature's title decides its group.
GROUPS = [
    ('Sharing and sync', r'sync|connect|household|shar|family|other phone|send|home assistant|carry on|jam'),
    ('Widgets, shortcuts and the car', r'widget|shortcut|tile|quick|notification|android auto|car mode|lock-screen|default camera'),
    ('Your data, in and out', r'import|export|bring in|your data|backup|move|lock-in|recycle|print|old versions|never lost'),
    ('Privacy and safety', r'priva|lock|scam|secur|screenshot|block|safe|who sees|what .* sends|careful'),
    ('And the rest', r'tinker|feedback|extras|the rest|like the family|settings like'),
]
MAIN_GROUP = 'The main things'
