import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify

from clients.models import Client
from companies.models import Company
from interactions.models import Interaction

MANAGER_PASSWORD = "Gestion-Crm-2026"
SALES_PASSWORD = "Ventas-Crm-2026"

MANAGER = ("lmendez", "Laura", "Méndez")
SALESPEOPLE = [
    ("jruiz", "Javier", "Ruiz"),
    ("acastro", "Andrea", "Castro"),
    ("pnavarro", "Pablo", "Navarro"),
]

COMPANIES = [
    ("Talleres del Norte", Company.Sector.INDUSTRY, "Bilbao"),
    ("Clínica Ribera", Company.Sector.HEALTH, "Valencia"),
    ("Nube Sur Software", Company.Sector.TECHNOLOGY, "Málaga"),
    ("Academia Horizonte", Company.Sector.EDUCATION, "Salamanca"),
    ("Distribuciones Albar", Company.Sector.RETAIL, "Zaragoza"),
    ("Asesoría Puerta Real", Company.Sector.SERVICES, "Granada"),
    ("Datalia Analítica", Company.Sector.TECHNOLOGY, "Madrid"),
    ("Mobiliario Encina", Company.Sector.INDUSTRY, "Valladolid"),
    ("Farmacia Central Oriol", Company.Sector.HEALTH, "Barcelona"),
    ("Logística Meseta", Company.Sector.SERVICES, "Toledo"),
]

FIRST_NAMES = [
    "Lucía", "Marta", "Elena", "Carmen", "Sara", "Paula", "Irene", "Nuria", "Alba", "Rocío",
    "Daniel", "Sergio", "Álvaro", "Hugo", "Iván", "Raúl", "Óscar", "Diego", "Mario", "Íñigo",
]
LAST_NAMES = [
    "García", "López", "Martín", "Sánchez", "Pérez", "Gómez", "Fernández", "Díaz", "Moreno", "Muñoz",
    "Romero", "Alonso", "Gutiérrez", "Torres", "Ramos", "Serrano", "Molina", "Ortega", "Delgado", "Vidal",
]
POSITIONS = ["Gerente", "Director de compras", "Responsable de IT", "Administración", "Directora financiera", ""]

SUBJECTS = {
    Interaction.Kind.CALL: ["Llamada de presentación", "Llamada de seguimiento", "Consulta sobre precios", "Revisión de incidencia"],
    Interaction.Kind.EMAIL: ["Envío de propuesta", "Envío de catálogo", "Respuesta a dudas", "Confirmación de pedido"],
    Interaction.Kind.MEETING: ["Reunión inicial", "Demostración del producto", "Negociación de condiciones", "Reunión trimestral"],
    Interaction.Kind.NOTE: ["Nota interna", "Cliente pide volver a contactar", "Cambio de interlocutor", "Interesado en ampliar servicio"],
}

STATUS_WEIGHTS = {
    Client.Status.LEAD: 4,
    Client.Status.ACTIVE: 4,
    Client.Status.INACTIVE: 1,
    Client.Status.LOST: 1,
}

NUM_CLIENTS = 60
NUM_UNASSIGNED = 4


class Command(BaseCommand):
    help = "Crea datos de prueba: un responsable, tres comerciales, empresas, clientes e interacciones."

    def handle(self, *args, **options):
        # Semilla fija: cada ejecución genera los mismos datos, así get_or_create no duplica nada.
        rng = random.Random(2026)
        manager = self.create_user(MANAGER, get_user_model().Role.MANAGER, MANAGER_PASSWORD)
        self.give_user_admin_permissions(manager)
        salespeople = [self.create_user(data, get_user_model().Role.SALES, SALES_PASSWORD) for data in SALESPEOPLE]
        companies = self.create_companies()
        clients = self.create_clients(rng, companies, salespeople)
        created_interactions = self.create_interactions(rng, clients, manager)

        self.stdout.write(self.style.SUCCESS(
            f"Datos de prueba listos: {len(salespeople) + 1} usuarios, {len(companies)} empresas, "
            f"{len(clients)} clientes y {Interaction.objects.count()} interacciones "
            f"({created_interactions} nuevas)."
        ))

    def create_user(self, data, role, password):
        username, first_name, last_name = data
        user, created = get_user_model().objects.get_or_create(
            username=username,
            defaults={
                "first_name": first_name,
                "last_name": last_name,
                "email": f"{username}@example.com",
                "role": role,
                "is_staff": role == get_user_model().Role.MANAGER,
            },
        )
        if created:
            user.set_password(password)
            user.save()
        return user

    def give_user_admin_permissions(self, manager):
        permissions = Permission.objects.filter(
            content_type__app_label="accounts",
            codename__in=["view_user", "add_user", "change_user"],
        )
        manager.user_permissions.add(*permissions)

    def create_companies(self):
        companies = []
        for name, sector, city in COMPANIES:
            company, _ = Company.objects.get_or_create(name=name, defaults={"sector": sector, "city": city})
            companies.append(company)
        return companies

    def create_clients(self, rng, companies, salespeople):
        statuses = list(STATUS_WEIGHTS)
        weights = list(STATUS_WEIGHTS.values())
        clients = []
        for i in range(NUM_CLIENTS):
            first_name = rng.choice(FIRST_NAMES)
            last_name = f"{rng.choice(LAST_NAMES)} {rng.choice(LAST_NAMES)}"
            company = rng.choice(companies + [None])
            status = rng.choices(statuses, weights)[0]
            position = rng.choice(POSITIONS)
            phone = f"6{rng.randint(10000000, 99999999)}"
            assigned_to = None if i < NUM_UNASSIGNED else salespeople[i % len(salespeople)]
            email = f"{slugify(first_name)}.{slugify(last_name.split()[0])}{i + 1}@example.com"
            client, _ = Client.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "company": company,
                    "status": status,
                    "position": position,
                    "phone": phone,
                    "assigned_to": assigned_to,
                },
            )
            clients.append(client)
        return clients

    def create_interactions(self, rng, clients, manager):
        now = timezone.now()
        all_subjects = [(kind, subject) for kind, subjects in SUBJECTS.items() for subject in subjects]
        created_count = 0
        for client in clients:
            for kind, subject in rng.sample(all_subjects, rng.randint(1, 6)):
                date = now - timedelta(days=rng.randint(0, 175), hours=rng.randint(0, 9))
                next_action_date = None
                if (now - date).days < 45 and rng.random() < 0.6:
                    next_action_date = date.date() + timedelta(days=rng.randint(7, 45))
                _, created = Interaction.objects.get_or_create(
                    client=client,
                    subject=subject,
                    defaults={
                        "kind": kind,
                        "user": client.assigned_to or manager,
                        "date": date,
                        "notes": "Datos de prueba generados con el comando seed.",
                        "next_action_date": next_action_date,
                    },
                )
                created_count += created
        return created_count
