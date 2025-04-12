from django import forms

class FechaIntervaloForm(forms.Form):
    start_date = forms.DateField(widget=forms.SelectDateWidget(years=range(2020, 2026)))
    end_date = forms.DateField(widget=forms.SelectDateWidget(years=range(2020, 2026)))
