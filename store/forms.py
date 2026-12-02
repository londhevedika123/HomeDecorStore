from django import forms
from .models import Address


class AddressForm(forms.ModelForm):

    class Meta:

        model = Address

        fields = [
            "full_name",
            "mobile",
            "pincode",
            "house",
            "area",
            "landmark",
            "city",
            "state",
        ]

        widgets = {

            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Full Name"
            }),

            "mobile": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Mobile Number"
            }),

            "pincode": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Pincode"
            }),

            "house": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "House No / Building"
            }),

            "area": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Area / Street"
            }),

            "landmark": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Landmark"
            }),

            "city": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "City"
            }),

            "state": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "State"
            }),

        }