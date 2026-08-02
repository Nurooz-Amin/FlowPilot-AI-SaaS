from django.db import transaction
import secrets
import string
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from apps.companies.models import Company
from .models import User

class UserSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    class Meta:
        model = User
        fields = ['id','email','first_name','last_name','role','job_title','phone','avatar','company','company_name','is_active','date_joined']
        read_only_fields = ['id','company','company_name','role','is_active','date_joined']

class RegisterSerializer(serializers.Serializer):
    company_name = serializers.CharField(max_length=160)
    first_name = serializers.CharField(max_length=80)
    last_name = serializers.CharField(max_length=80, required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value.lower()

    @transaction.atomic
    def create(self, validated_data):
        company_name = validated_data.pop('company_name')
        base_slug = slugify(company_name) or 'company'
        slug = base_slug
        counter = 2
        while Company.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{counter}'
            counter += 1
        user = User.objects.create_user(role=User.Roles.OWNER, **validated_data)
        company = Company.objects.create(name=company_name, slug=slug, owner=user)
        user.company = company
        user.save(update_fields=['company'])
        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {'user': UserSerializer(instance).data, 'access': str(refresh.access_token), 'refresh': str(refresh)}

class TeamMemberCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8, required=False)
    class Meta:
        model = User
        fields = ['id','email','first_name','last_name','role','job_title','phone','password','is_active']

    def validate_role(self, value):
        requester = self.context['request'].user
        if value == User.Roles.OWNER or (value == User.Roles.ADMIN and requester.role != User.Roles.OWNER):
            raise serializers.ValidationError('You cannot assign this role.')
        return value

    def create(self, validated_data):
        alphabet = string.ascii_letters + string.digits + '!@#$%'
        generated_password = ''.join(secrets.choice(alphabet) for _ in range(16))
        password = validated_data.pop('password', generated_password)
        return User.objects.create_user(company=self.context['request'].user.company, password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
