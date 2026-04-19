from django.db import models
from simple_history.models import HistoricalRecords

class Company(models.Model):
    name = models.CharField(max_length=255, help_text="企业名称")
    registration_number = models.CharField(max_length=255, unique=True, help_text="统一社会信用代码/注册号")
    legal_representative = models.CharField(max_length=255, help_text="法定代表人", blank=True, null=True)
    capital = models.DecimalField(max_digits=15, decimal_places=2, help_text="注册资本", blank=True, null=True)
    establishment_date = models.DateField(help_text="成立日期", blank=True, null=True)
    company_type = models.CharField(max_length=255, help_text="企业类型", blank=True, null=True)
    address = models.TextField(help_text="企业地址", blank=True, null=True)

    # 关联总公司/母公司，实现分公司/子公司结构
    parent_company = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='subsidiaries_or_branches',
        help_text="总公司/母公司"
    )
    is_branch = models.BooleanField(default=False, help_text="是否为分公司")
    is_subsidiary = models.BooleanField(default=False, help_text="是否为子公司")

    history = HistoricalRecords()

    def __str__(self):
        return self.name

class Executive(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='executives', help_text="所属企业")
    name = models.CharField(max_length=255, help_text="高管姓名")
    position = models.CharField(max_length=255, help_text="职务")
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.name} - {self.position} ({self.company.name})"

class Shareholder(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='shareholders', help_text="所属企业")
    name = models.CharField(max_length=255, help_text="股东名称")
    share_ratio = models.DecimalField(max_digits=5, decimal_places=2, help_text="持股比例(%)", blank=True, null=True)
    investment_amount = models.DecimalField(max_digits=15, decimal_places=2, help_text="认缴出资额", blank=True, null=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.name} - {self.share_ratio}% ({self.company.name})"
