from django import forms


class AnswerSubmissionForm(forms.Form):
    code = forms.CharField(
        label="Your answer",
        max_length=10000,
        widget=forms.Textarea(
            attrs={
                "class": "code-editor",
                "spellcheck": "false",
                "autocapitalize": "off",
                "autocomplete": "off",
                "autocorrect": "off",
                "aria-describedby": "practice-comparison-note",
            }
        ),
    )
