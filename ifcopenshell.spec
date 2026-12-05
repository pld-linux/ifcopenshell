#
# Conditional build:
%bcond_without	tests		# C++ unit tests

%define		tagver		0.9.0post1
Summary:	Open source IFC library and geometry engine
Summary(pl.UTF-8):	Otwarta biblioteka i silnik geometryczny dla formatu IFC
Name:		ifcopenshell
Version:	0.9.0.post1
Release:	3
License:	LGPL v3+
Group:		Applications/Engineering
#Source0Download: https://github.com/IfcOpenShell/IfcOpenShell/releases
Source0:	https://github.com/IfcOpenShell/IfcOpenShell/archive/ifcopenshell-python-%{tagver}/%{name}-%{tagver}.tar.gz
# Source0-md5:	64f7ce6fedcbd196999332617f2ecc63
Patch0:		system-svgpp.patch
Patch1:		rocksdb-32bit.patch
URL:		https://ifcopenshell.org/
BuildRequires:	CGAL-devel >= 5.6.2
# earlier CMake configs require TKIVtk* from OpenCASCADE-vtk-devel
BuildRequires:	OpenCASCADE-devel >= 8.0.2
BuildRequires:	OpenCOLLADA-devel
BuildRequires:	boost-devel >= 1:1.83
%{?with_tests:BuildRequires:	catch2-devel >= 3}
BuildRequires:	cmake >= 3.21
BuildRequires:	eigen3 >= 3.3.9
BuildRequires:	gmp-devel
BuildRequires:	libstdc++-devel >= 6:7
BuildRequires:	libxml2-devel >= 1:2.6.32
BuildRequires:	mpfr-devel
BuildRequires:	nlohmann-json-devel >= 3.6.1
BuildRequires:	proj-devel >= 9.4.1
BuildRequires:	python3-devel >= 1:3.10
BuildRequires:	rpm-pythonprov
BuildRequires:	rpmbuild(macros) >= 1.605
BuildRequires:	svgpp-devel
BuildRequires:	swig-python >= 4.1
Requires:	%{name}-libs = %{version}-%{release}
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
IfcOpenShell is an open source software library for working with the
Industry Foundation Classes (IFC) file format. This package contains
the command line tools: IfcConvert, converting IFC models to other
formats, IfcGeomServer and svgfill.

%description -l pl.UTF-8
IfcOpenShell to otwarta biblioteka do pracy z plikami w formacie IFC
(Industry Foundation Classes). Ten pakiet zawiera narzędzia wiersza
poleceń: IfcConvert, konwertujący modele IFC do innych formatów,
IfcGeomServer oraz svgfill.

%package libs
Summary:	IfcOpenShell shared libraries
Summary(pl.UTF-8):	Biblioteki współdzielone IfcOpenShell
Group:		Libraries

%description libs
IfcOpenShell shared libraries: IFC parser, geometry engine, schema,
geometry kernel and serializer plugins.

%description libs -l pl.UTF-8
Biblioteki współdzielone IfcOpenShell: parser IFC, silnik geometryczny
oraz wtyczki schematów, jąder geometrycznych i formatów zapisu.

%package devel
Summary:	Header files for IfcOpenShell libraries
Summary(pl.UTF-8):	Pliki nagłówkowe bibliotek IfcOpenShell
Group:		Development/Libraries
Requires:	%{name}-libs = %{version}-%{release}
Requires:	CGAL-devel >= 5.6.2
Requires:	OpenCASCADE-devel >= 7.5.1
Requires:	OpenCOLLADA-devel
Requires:	boost-devel >= 1:1.83
Requires:	eigen3 >= 3.3.9
Requires:	libstdc++-devel >= 6:7
Requires:	nlohmann-json-devel >= 3.6.1
Requires:	proj-devel >= 9.4.1

%description devel
Header files for IfcOpenShell libraries.

%description devel -l pl.UTF-8
Pliki nagłówkowe bibliotek IfcOpenShell.

%package -n python3-ifcopenshell
Summary:	Python bindings and API for IfcOpenShell
Summary(pl.UTF-8):	Wiązania Pythona i API dla IfcOpenShell
Group:		Libraries/Python
Requires:	%{name}-libs = %{version}-%{release}
Requires:	python3-dateutil
Requires:	python3-isodate
Requires:	python3-lark
Requires:	python3-numpy
Requires:	python3-pyparsing
Requires:	python3-shapely
Requires:	python3-typing_extensions

%description -n python3-ifcopenshell
Python bindings, utility functions and high-level API for
IfcOpenShell.

%description -n python3-ifcopenshell -l pl.UTF-8
Wiązania Pythona, funkcje narzędziowe i wysokopoziomowe API dla
IfcOpenShell.

%prep
%setup -q -n IfcOpenShell-ifcopenshell-python-%{tagver}
%patch -P0 -p1
%patch -P1 -p1

# set by upstream release tooling (src/ifcopenshell-python/Makefile)
%{__sed} -i -e 's/version = "0.0.0"/version = "%{version}"/' src/ifcopenshell-python/ifcopenshell/__init__.py

%build
%ifarch %{ix86} x32
# with default settings g++ runs out of memory on CGAL sources on 32-bit x86
CXXFLAGS="%{rpmcxxflags} --param ggc-min-expand=20 --param ggc-min-heapsize=65536"
%endif
%cmake -S cmake -B build \
	-DBUILD_CONVERT=ON \
	-DBUILD_EXAMPLES=OFF \
	-DBUILD_GEOMSERVER=ON \
	-DBUILD_IFCGEOM=ON \
	%{?with_tests:-DBUILD_IFCOPENSHELL_GEOMETRY_TESTS=ON} \
	%{?with_tests:-DBUILD_IFCOPENSHELL_PARSE_TESTS=ON} \
	-DBUILD_IFCPYTHON=ON \
	-DCOLLADA_SUPPORT=ON \
	%{?with_tests:-DFETCHCONTENT_TRY_FIND_PACKAGE_MODE=ALWAYS} \
	-DGLTF_SUPPORT=ON \
	-DPYTHON_EXECUTABLE=%{__python3} \
	-DPYTHON_MODULE_INSTALL_DIR=%{py3_sitedir} \
	-DSVGPP_INCLUDE=%{_includedir} \
	-DUSD_SUPPORT=OFF \
	-DWITH_CGAL=ON \
	-DWITH_MANIFOLD=OFF \
	-DWITH_OPENCASCADE=ON \
	-DWITH_PROJ=ON \
	-DWITH_ROCKSDB=OFF

%{__make} -C build

%if %{with tests}
ctest --test-dir build
%endif

%install
rm -rf $RPM_BUILD_ROOT

%{__make} -C build install \
	DESTDIR=$RPM_BUILD_ROOT

%py3_comp $RPM_BUILD_ROOT%{py3_sitedir}/ifcopenshell
%py3_ocomp $RPM_BUILD_ROOT%{py3_sitedir}/ifcopenshell

%clean
rm -rf $RPM_BUILD_ROOT

%post	libs -p /sbin/ldconfig
%postun	libs -p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%attr(755,root,root) %{_bindir}/IfcConvert
%attr(755,root,root) %{_bindir}/IfcGeomServer
%attr(755,root,root) %{_bindir}/svgfill

%files libs
%defattr(644,root,root,755)
%doc README.md
%{_libdir}/libifcopenshell.geometry.so.*.*.*
%ghost %{_libdir}/libifcopenshell.geometry.so.0.9
%{_libdir}/libifcopenshell.geometry.writer.so.*.*.*
%ghost %{_libdir}/libifcopenshell.geometry.writer.so.0.9
%{_libdir}/libifcopenshell.parse.so.*.*.*
%ghost %{_libdir}/libifcopenshell.parse.so.0.9
%{_libdir}/libifcopenshell.plugin.so.*.*.*
%ghost %{_libdir}/libifcopenshell.plugin.so.0.9
# plugins, loaded by file name
%{_libdir}/ifcopenshell_*.so

%files devel
%defattr(644,root,root,755)
%{_libdir}/libifcopenshell.geometry.so
%{_libdir}/libifcopenshell.geometry.writer.so
%{_libdir}/libifcopenshell.parse.so
%{_libdir}/libifcopenshell.plugin.so
%{_includedir}/ifcgeom
%{_includedir}/ifcparse
%{_includedir}/plugin
%{_includedir}/serializers
%{_includedir}/svgfill
%{_libdir}/cmake/IfcOpenShell

%files -n python3-ifcopenshell
%defattr(644,root,root,755)
%{py3_sitedir}/ifcopenshell
