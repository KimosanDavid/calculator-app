%global debug_package %{nil}
%define __os_install_post %{nil}

Name:           my-calculator
Version:        1.0.0
Release:        1%{?dist}
Summary:        Simple GUI Calculator on Python Tkinter
License:        MIT
Source0:        my-calculator

%description
Simple GUI Calculator with history and clipboard support.

%install
mkdir -p %{buildroot}/usr/local/bin
install -m 755 %{SOURCE0} %{buildroot}/usr/local/bin/my-calculator

%files
/usr/local/bin/my-calculator