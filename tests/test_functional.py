import pytest

from src.manager import Manager
from src.models import Apartment, Bill, Parameters, Tenant, Transfer


@pytest.fixture
def manager():
    manager = Manager(Parameters())

    manager.apartments = {
        "apart-test": Apartment(
            key="apart-test",
            name="Test",
            location="Test 1",
            area_m2=60,
            rooms={
                "room-1": {"name": "Bigger Room", "area_m2": 20},
                "room-2": {"name": "Medium Room", "area_m2": 18},
                "room-3": {"name": "Smaller Room", "area_m2": 15},
            },
        )
    }

    manager.tenants = {
        "tenant-1": Tenant(
            name="Jan Nowak",
            apartment="apart-test",
            room="room-1",
            rent_pln=1000.0,
            deposit_pln=2000.0,
            date_agreement_from="2025-01-01",
            date_agreement_to="2025-12-31",
        ),
        "tenant-2": Tenant(
            name="Adam Kowalski",
            apartment="apart-test",
            room="room-1",
            rent_pln=1000.0,
            deposit_pln=2000.0,
            date_agreement_from="2025-01-01",
            date_agreement_to="2025-12-31",
        ),
        "tenant-3": Tenant(
            name="Ewa Adamska",
            apartment="apart-test",
            room="room-1",
            rent_pln=1000.0,
            deposit_pln=2000.0,
            date_agreement_from="2025-01-01",
            date_agreement_to="2025-12-31",
        ),
    }

    manager.bills = [
        Bill(
            apartment="apart-test",
            date_due="2025-02-15",
            settlement_year=2025,
            settlement_month=1,
            amount_pln=700.0,
            type="rent",
        ),
        Bill(
            apartment="apart-test",
            date_due="2025-02-12",
            settlement_year=2025,
            settlement_month=1,
            amount_pln=300.0,
            type="electricity",
        ),
    ]

    manager.transfers = [
        Transfer(
            amount_pln=2000.0,
            date="2025-01-04",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-1",
        ),
        Transfer(
            amount_pln=3000.0,
            date="2025-01-05",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-2",
        ),
        Transfer(
            amount_pln=1000.0,
            date="2025-02-05",
            settlement_year=2025,
            settlement_month=2,
            tenant="tenant-3",
        ),
        Transfer(
            amount_pln=1001.0,
            date="2025-03-05",
            settlement_year=2025,
            settlement_month=3,
            tenant="tenant-1",
        ),
    ]

    return manager


def test_tenants_sum_equals_apartment_costs(manager):
    costs = manager.get_apartment_costs("apart-test", 2025, 1)
    assert costs == 1000.0

    apartment_settlement = manager.get_settlement("apart-test", 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(apartment_settlement)

    total = sum(ts.total_due_pln for ts in tenants_settlements)
    assert total == pytest.approx(costs)


def test_each_tenant_gets_fair_share(manager):
    apartment_settlement = manager.get_settlement("apart-test", 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(apartment_settlement)

    assert len(tenants_settlements) == 3
    for tenant_settlement in tenants_settlements:
        assert tenant_settlement.total_due_pln == pytest.approx(1000.0 / 3)


def test_month_without_bills_gives_zero(manager):
    apartment_settlement = manager.get_settlement("apart-test", 2025, 5)
    tenants_settlements = manager.create_tenants_settlements(apartment_settlement)

    total = sum(ts.total_due_pln for ts in tenants_settlements)
    assert total == 0.0


def test_get_tax(manager):
    assert manager.get_tax(2025, 1, 0.085) == 425
    assert manager.get_tax(2025, 2, 0.085) == 85


def test_get_tax_rounds_to_full_pln(manager):
    assert manager.get_tax(2025, 3, 0.085) == 85


def test_get_tax_month_without_transfers(manager):
    assert manager.get_tax(2025, 4, 0.085) == 0


def test_get_tax_wrong_month(manager):
    with pytest.raises(ValueError):
        manager.get_tax(2025, 13, 0.085)
