import moviepy, sys, pkgutil, traceback
print('moviepy module file:', getattr(moviepy, '__file__', 'built-in or package'))
try:
    print('moviepy __path__:', moviepy.__path__)
    for m in pkgutil.iter_modules(moviepy.__path__):
        print('  -', m.name)
except Exception as e:
    print('Failed to list moviepy path or modules:', e)

try:
    import moviepy.editor as ed
    print('moviepy.editor imported OK:', ed)
except Exception as e:
    print('Error importing moviepy.editor:', type(e), e)
    traceback.print_exc()
