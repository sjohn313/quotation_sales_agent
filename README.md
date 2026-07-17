# Sales Quoting Tool

FastAPI app that collects customer info from a web form, generates the price, duration, and deliverables sections with an LLM, and fills them into a Microsoft Word quote template for download.

## Running

```
pip install -r requirements.txt
uvicorn main:app --reload
```

Requires a `.env` file with `AZURE_OPENAI_API_KEY` set.

## Adding a Word quote template

Templates are regular Microsoft Word (`.docx`) files stored in the `assets/` folder. The app fills them in using **content controls** — named fields you insert from Word's Developer tab. To create or edit a template:

### 1. Turn on the Developer tab in Word

1. Open Word and go to **File → Options → Customize Ribbon**.
2. In the right-hand list, check **Developer** and click **OK**.

### 2. Insert Rich Text Content Controls

1. Place your cursor where a generated value should appear (e.g. where the customer's name or the price section goes).
2. On the **Developer** tab, in the **Controls** group, click **Rich Text Content Control** (the `Aa` icon with bold formatting). A Plain Text Content Control also works, but Rich Text is recommended for multi-paragraph sections like price, duration, and deliverables.
3. Repeat for every field the app should fill in.

### 3. Set the Tag (and Title) in Properties

1. Click inside a content control, then click **Properties** on the Developer tab.
2. Set the **Tag** to the field name the app uses — this must match **exactly** (the code matches on Tag first, and falls back to Title). Setting the **Title** to the same value is good practice.

The field names currently sent by the app (see the dict passed to `create_word_document` in `main.py`):

| Tag | Content |
| --- | --- |
| `customer_name` | Customer name from the form |
| `project_type` | Project type from the form |
| `contract_length` | Contract length from the form |
| `contract_vehicle` | Contract vehicle from the form |
| `propulsion_type` | Propulsion type from the form |
| `test_scope` | Test scope from the form |
| `dur_schedule` | Duration/schedule from the form |
| `location` | Location from the form |
| `price` | LLM-generated price section |
| `duration` | LLM-generated duration section |
| `deliverables` | LLM-generated deliverables section |

Every key in that dict must have a matching content control in the template, or the app raises an error listing the tags it did find. If your template doesn't need a field, delete that line from the dict in `main.py`.

### 4. Register the template in the app

1. Save the `.docx` file into `assets/`.
2. Add it to `template_choice()` in `source/download.py`, mapping the dropdown label to the file path:

   ```python
   if choice == "Quote Template 3":
       TEMPLATE_PATH = os.path.join("assets", "My_New_Template.docx")
   ```

3. If it's a new option, add it to the **Quote Template** dropdown in `index.html` (the `<select name="quote_template">` element) with the same label.
