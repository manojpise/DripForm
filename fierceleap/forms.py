from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(
        label='Full Name',
        max_length=100,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Enter your full name',
                'autocomplete': 'name',
                'enterkeyhint': 'next',
            }
        ),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(
            attrs={
                'placeholder': 'you@example.com',
                'autocomplete': 'email',
                'autocorrect': 'off',
                'autocapitalize': 'none',
                'spellcheck': 'false',
                'enterkeyhint': 'next',
            }
        ),
    )
    domain = forms.ChoiceField(
        label='Internship Domain',
        choices=[
            ('digital_marketing', 'Digital Marketing'),
            ('web_development', 'Web Development'),
            ('data_analysis', 'Data Analysis'),
        ],
    )
    duration = forms.ChoiceField(
        label='Duration',
        choices=[
            ('1', '1 month'),
            ('2', '2 months'),
            ('3', '3 months'),
            ('4', '4 months'),
            ('5', '5 months'),
            ('6', '6 months'),
        ],
    )

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if len(name) < 2:
            raise forms.ValidationError('Please enter your full name (at least 2 characters).')
        return name
