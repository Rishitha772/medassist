from django.shortcuts import render, redirect
from .models import Patient, User

def home(request):
    return render(request, 'home.html')

# LOGIN SYSTEM
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = User.objects.filter(username=username, password=password).first()

        if user:
            request.session['user'] = user.role
            request.session['username'] = user.username

            return redirect('booking' if user.role == "patient" else 'doctor_dashboard')

        return render(request, 'login.html', {"error": "Invalid credentials"})

    return render(request, 'login.html')


# SIGNUP (UPDATED WITH PROFILE DATA)
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        # PROFILE FIELDS
        full_name = request.POST.get("full_name")
        age = request.POST.get("age")
        phone = request.POST.get("phone")

        specialization = request.POST.get("specialization")
        education = request.POST.get("education")

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {"error": "Username already exists"})

        user = User.objects.create(
            username=username,
            password=password,
            role=role,
            full_name=full_name,
            age=age if age else None,
            phone=phone,
            specialization=specialization if role == "doctor" else "",
            education=education if role == "doctor" else ""
        )

        request.session['user'] = user.role
        request.session['username'] = user.username

        # REDIRECT TO PROFILE AFTER SIGNUP
        return redirect('profile')

    return render(request, 'signup.html')


# LOGOUT
def logout_view(request):
    request.session.flush()
    return redirect('login')


# PROFILE (🔥 UPDATED TO SHOW + UPDATE FULL DATA)
def profile(request):
    if not request.session.get('user'):
        return redirect('login')

    user = User.objects.get(username=request.session.get('username'))

    if request.method == "POST":
        user.full_name = request.POST.get("full_name")
        user.age = request.POST.get("age") or None
        user.phone = request.POST.get("phone")

        # Doctor-specific fields
        if user.role == "doctor":
            user.specialization = request.POST.get("specialization")
            user.education = request.POST.get("education")

        user.save()

        return redirect('profile')

    return render(request, 'profile.html', {
        "user_data": user
    })


#  DOCTOR DASHBOARD
def doctor_dashboard(request):
    if request.session.get('user') != 'doctor':
        return redirect('login')

    doctor_info = {
        "name": f"Dr. {request.session.get('username')}",
        "specialization": "General Physician",
        "education": "MBBS, MD"
    }

    emergency_count = Patient.objects.filter(status="waiting", priority=5).count()

    return render(request, 'doctor_dashboard.html', {
        "doctor": doctor_info,
        "emergency_count": emergency_count
    })


# PRIORITY LOGIC
def calculate_priority(symptom, temperature, duration, other_symptoms):
    priority = 1
    symptom = symptom.lower()
    other_symptoms = [s.lower() for s in other_symptoms]

    if symptom in ["chest pain", "breathing problem", "severe injury", "fainting", "paralysis"]:
        return 5

    if symptom in ["high fever", "migraine", "dizziness"]:
        priority = 4

    if symptom == "fever":
        if temperature >= 103:
            priority = 4
        elif temperature >= 101:
            priority = 3
        else:
            priority = 2

    if symptom in ["vomiting", "diarrhea", "stomach pain"]:
        priority = 3

    if duration >= 3:
        priority += 1

    return min(priority, 5)


# BOOKING
def booking(request):
    if request.session.get('user') != 'patient':
        return redirect('login')

    if request.method == "POST":
        name = request.POST['name']
        symptom = request.POST['symptom']

        temp_value = request.POST.get('temperature')
        temperature = float(temp_value) if temp_value else 0

        duration = int(request.POST['duration'])
        other_symptoms = request.POST.getlist('other_symptoms')

        if Patient.objects.filter(name=name, status="waiting").exists():
            return render(request, 'booking.html', {"error": "Patient already in queue"})

        priority = calculate_priority(symptom, temperature, duration, other_symptoms)

        token = Patient.objects.filter(status="waiting").count() + 1

        Patient.objects.create(
            name=name,
            symptom=symptom,
            temperature=temperature,
            duration=duration,
            other_symptoms=", ".join(other_symptoms),
            priority=priority,
            token_number=token,
            status="waiting"
        )

        return redirect('queue')

    return render(request, 'booking.html')


# QUEUE
def queue(request):
    if not request.session.get('user'):
        return redirect('login')

    patients = Patient.objects.filter(status="waiting")
    patients = sorted(patients, key=lambda x: (-x.priority, x.booking_time))

    queue_data = []
    emergency_count = 0
    normal_index = 0

    for p in patients:
        if p.priority == 5:
            emergency_count += 1
            wait_time = 0
        else:
            normal_index += 1
            wait_time = normal_index * 8

        queue_data.append({
            "patient": p,
            "wait": wait_time
        })

    return render(request, 'queue.html', {
        "queue": queue_data,
        "total": len(queue_data),
        "emergency_count": emergency_count
    })


# NEXT PATIENT
def next_patient(request):
    if request.session.get('user') != 'doctor':
        return redirect('login')

    patient = Patient.objects.filter(status="waiting")\
        .order_by('-priority', 'booking_time')\
        .first()

    if patient:
        patient.status = "done"
        patient.save()

    return redirect('queue')


# COMPLETED
def completed_patients(request):
    if request.session.get('user') != 'doctor':
        return redirect('login')

    query = request.GET.get('search')
    date = request.GET.get('date')

    patients = Patient.objects.filter(status="done")

    if query:
        patients = patients.filter(name__icontains=query)

    if date:
        patients = patients.filter(booking_time__date=date)

    patients = patients.order_by('-booking_time')

    return render(request, 'completed.html', {"patients": patients})


# SEARCH
def search_patient(request):
    query = request.GET.get('q')

    patients = Patient.objects.filter(
        name__icontains=query,
        status="waiting"
    ) if query else []

    return render(request, 'queue.html', {"queue": patients})