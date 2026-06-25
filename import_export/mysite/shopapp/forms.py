from django import forms

from shopapp.models import Product


class CSVImportForm(forms.Form):
    csv_file = forms.FileField(label="CSV file")

    def clean_csv_file(self):
        csv_file = self.cleaned_data["csv_file"]
        if not csv_file.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a CSV file.")
        return csv_file


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "description", "discount", "preview"

    images = forms.ImageField(
        widget=forms.ClearableFileInput(attrs={"multiple": True}),
    )
