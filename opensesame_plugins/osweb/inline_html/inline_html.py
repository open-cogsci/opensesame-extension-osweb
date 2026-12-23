# coding=utf-8
from libopensesame.py3compat import *
from libopensesame.item import Item
from libopensesame.oslogging import oslogger


class InlineHtml(Item):

    reference_doc = '''# Reference for inline_html in OSWeb (unindented item body, without `define`).
# Displays custom HTML instead of the OSWeb canvas. Desktop runs only warn.
set description "Embeds custom HTML"
__html__
<p>Enter your name: {subject_nr}</p>
<input type="text" name="text_response" required>
<p>Select an age group:</p>
<input type="radio" id="young" name="age" value="young" required>
<label for="young">Under 30</label>
<input type="radio" id="older" name="age" value="older">
<label for="older">30 or older</label>
<input type="submit" value="Continue">
__end__
# input/select/textarea name attributes become experimental variables on submit.
# required fields must be completed. For checkbox/radio inputs, id supplies the
# stored value (otherwise value is used). Submit resumes OSWeb and completes item.
# Braces outside <script> tags are evaluated as variables. Inside script tags,
# JavaScript can use pool['file.png'].data.src for file-pool image URLs.
'''

    def reset(self):
        
        self.var.html = '''<input type='text' name='text_response'>
<input type='submit' value='ok'>'''

    def run(self):
        
        oslogger.warning(
            'inline_html items require OSWeb and do nothing on the desktop'
        )
