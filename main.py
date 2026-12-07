
import csv
from datetime import date, timedelta

class MemberLoanRecord:
    def __init__(self, member="", due=""):
        self.member, self.due = member, due

class Book:
    def __init__(self, title, cid, status="available", member="", due=""):
        self.title, self.cid, self.status = title, cid, status
        self.loan = MemberLoanRecord(member, due)

class Reservation:
    def __init__(self, member, title):
        self.member, self.title = member, title

class LibraryInventory:
    def __init__(self):
        self.books, self.reservations = [], []
        self.fine = 5
        self.load()

    def load(self):
        try:
            with open("records.csv") as f:
                for r in csv.reader(f):
                    if len(r) != 6: continue
                    if r[0] == "BOOK":
                        self.books.append(Book(r[1], r[2], r[3], r[4], r[5]))
                    elif r[0] == "RESERVATION":
                        self.reservations.append(Reservation(r[4], r[1]))
        except FileNotFoundError:
            self.save()
        except (OSError, csv.Error) as e:
            print("Database error:", e)

    def save(self):
        try:
            with open("records.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["type", "title", "id", "status", "member", "due"])
                for b in self.books:
                    w.writerow(["BOOK", b.title, b.cid, b.status, b.loan.member, b.loan.due])
                for r in self.reservations:
                    w.writerow(["RESERVATION", r.title, "", "waiting", r.member, ""])
        except OSError as e:
            print("Save error:", e)

    def add_book(self, title, copies):
        try:
            if not title.strip() or copies <= 0: raise ValueError("Invalid details")
            for i in range(copies):
                self.books.append(Book(title, str(len(self.books) + 1)))
            self.save()
            print("Books added successfully")
        except (ValueError, AttributeError) as e:
            print(e)

    def checkout_book(self, member, title, due=None):
        try:
            due = date.fromisoformat(due) if due else date.today() + timedelta(days=14)
            for b in self.books:
                if b.title == title and b.status == "reserved" and b.loan.member == member:
                    break
                if b.title == title and b.status == "available":
                    break
            else:
                print("Book unavailable")
                return

            b.status, b.loan = "issued", MemberLoanRecord(member, due.isoformat())
            self.save()
            print("Book issued successfully")
        except (ValueError, AttributeError) as e:
            print("Error:", e)

    def calculate_fine(self, due):
        try:
            return max(0, (date.today() - date.fromisoformat(due)).days) * self.fine
        except (ValueError, TypeError):
            raise ValueError("Invalid date")

    def return_book(self, member, title):
        for b in self.books:
            if b.title == title and b.status == "issued" and b.loan.member == member:
                print("Fine: Rs.", self.calculate_fine(b.loan.due))
                b.status, b.loan = "available", MemberLoanRecord()
                for r in self.reservations:
                    if r.title == title:
                        b.status, b.loan = "reserved", MemberLoanRecord(r.member)
                        self.reservations.remove(r)
                        print("Allocated to:", b.loan.member)
                        break
                self.save()
                print("Book returned")
                return
        print("Book record not found")

    def reserve_book(self, member, title):
        if not any(b.title == title for b in self.books):
            print("Book does not exist")
            return
        if any(b.title == title and b.loan.member == member and b.status in ("issued", "reserved") for b in self.books) or any(r.title == title and r.member == member for r in self.reservations):
            print("Already borrowed or reserved")
            return
        if any(b.title == title and b.status == "available" for b in self.books):
            print("Book available. Checkout instead")
            return
        self.reservations.append(Reservation(member, title))
        self.save()
        print("Reservation added")

    def cancel_reservation(self, member, title):
        for r in self.reservations:
            if r.member == member and r.title == title:
                self.reservations.remove(r)
                self.save()
                print("Reservation cancelled")
                return
        for b in self.books:
            if b.title == title and b.status == "reserved" and b.loan.member == member:
                b.status, b.loan = "available", MemberLoanRecord()
                self.save()
                print("Reservation cancelled")
                return
        print("Reservation not found")

    def show_overdue_members(self):
        for b in self.books:
            if b.status == "issued" and b.loan.due:
                try:
                    if date.fromisoformat(b.loan.due) < date.today():
                        print(b.loan.member, "|", b.title, "| Fine: Rs.", self.calculate_fine(b.loan.due))
                except ValueError:
                    print("Invalid date:", b.loan.due)

    def show_available_copies(self):
        for b in self.books:
            if b.status == "available":
                print(b.title, "| Copy:", b.cid)

    def show_reservation_status(self):
        for i, r in enumerate(self.reservations, 1):
            print(i, "|", r.member, "|", r.title)
        for b in self.books:
            if b.status == "reserved":
                print("Allocated:", b.loan.member, "|", b.title)


if __name__ == "__main__":
    lib = LibraryInventory()
    while True:
        print("\n1.Add Book  2.Checkout  3.Return  4.Reserve  5.Cancel")
        print("6.Calculate Fine  7.Overdue  8.Available  9.Reservations  10.Exit")
        try:
            c = int(input("Choice: "))
            if c == 1: lib.add_book(input("Title: "), int(input("Copies: ")))
            elif c == 2: lib.checkout_book(input("Member: "), input("Title: "), input("Due date (YYYY-MM-DD or blank): ") or None)
            elif c == 3: lib.return_book(input("Member: "), input("Title: "))
            elif c == 4: lib.reserve_book(input("Member: "), input("Title: "))
            elif c == 5: lib.cancel_reservation(input("Member: "), input("Title: "))
            elif c == 6: print("Fine: Rs.", lib.calculate_fine(input("Due date: ")))
            elif c == 7: lib.show_overdue_members()
            elif c == 8: lib.show_available_copies()
            elif c == 9: lib.show_reservation_status()
            elif c == 10: lib.save(); break
            else: print("Invalid choice")
        except ValueError:
            print("Invalid input")
