import bpy, os
bpy.context.preferences.filepaths.save_version=0
p=os.path.join(os.path.dirname(bpy.data.filepath),'../../audit/massing_university_book_store_717bf2c/second_pass/revision_r01/interior_enhance.py')
exec(compile(open(p,encoding='utf8').read(),p,'exec'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
