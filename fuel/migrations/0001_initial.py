# Generated manually for fuel app

from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='FuelStation',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('truckstop_name', models.CharField(max_length=256)),
                ('address', models.CharField(blank=True, max_length=512)),
                ('city', models.CharField(max_length=128)),
                ('state', models.CharField(max_length=16)),
                ('latitude', models.FloatField(db_index=True)),
                ('longitude', models.FloatField(db_index=True)),
                ('retail_price', models.DecimalField(decimal_places=3, max_digits=6, db_index=True)),
            ],
            options={
                'ordering': ['retail_price', 'city', 'state'],
            },
        ),
        migrations.AddIndex(
            model_name='fuelstation',
            index=models.Index(fields=['latitude'], name='fuel_fuelsta_latitude_123456'),
        ),
        migrations.AddIndex(
            model_name='fuelstation',
            index=models.Index(fields=['longitude'], name='fuel_fuelsta_longitude_123456'),
        ),
        migrations.AddIndex(
            model_name='fuelstation',
            index=models.Index(fields=['retail_price'], name='fuel_fuelsta_retail_p_123456'),
        ),
    ]