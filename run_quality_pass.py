import os, sys, types
# stub moviepy.editor like test_preview does to avoid import errors
if 'moviepy.editor' not in sys.modules:
	fake_moviepy = types.ModuleType('moviepy')
	fake_editor = types.ModuleType('moviepy.editor')
	def _stub(*a, **k):
		raise RuntimeError('stubbed moviepy used in test')
	fake_editor.VideoFileClip = _stub
	fake_editor.concatenate_videoclips = _stub
	sys.modules['moviepy'] = fake_moviepy
	sys.modules['moviepy.editor'] = fake_editor

from script import select_best_image_by_score

photos_dir = r"C:\clients\mon_client_test\exports\preview_all"
print('Running quality pass on', photos_dir)
best = select_best_image_by_score(photos_dir, reseau='Instagram', type_post='Post')
print('Best selected:', best)
