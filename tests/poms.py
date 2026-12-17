"""Small pom documents shared by the pom tests."""

PROJECT = """<?xml version="1.0" encoding="UTF-8"?>
<project>
    <modelVersion>4.0.0</modelVersion>
    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>4.2.0</version>
        <relativePath/>
    </parent>
    <properties>
        <java.version>21</java.version>
    </properties>
    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc</artifactId>
        </dependency>
<!--        <dependency>
            <groupId>org.projectlombok</groupId>
            <artifactId>lombok</artifactId>
        </dependency> -->
        <dependency>
            <groupId>org.springdoc</groupId>
            <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
            <version>3.2.1</version>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
"""


def reference(*dependencies: str, boms: str = "", properties: str = "") -> str:
    """A pom laid out like Initializr's, tab-indented, with the given artifactIds."""
    deps = "".join(
        f"\t\t<dependency>\n\t\t\t<groupId>{group}</groupId>\n"
        f"\t\t\t<artifactId>{artifact}</artifactId>\n\t\t</dependency>\n"
        for group, artifact in (d.split(":") for d in dependencies))
    management = (f"\t<dependencyManagement>\n\t\t<dependencies>\n{boms}"
                  f"\t\t</dependencies>\n\t</dependencyManagement>\n") if boms else ""
    return (f"<project>\n\t<modelVersion>4.0.0</modelVersion>\n"
            f"\t<properties>\n\t\t<java.version>17</java.version>\n{properties}\t</properties>\n"
            f"\t<dependencies>\n{deps}\t</dependencies>\n{management}</project>\n")


CLOUD_BOM = ("\t\t\t<dependency>\n\t\t\t\t<groupId>org.springframework.cloud</groupId>\n"
             "\t\t\t\t<artifactId>spring-cloud-dependencies</artifactId>\n"
             "\t\t\t\t<version>${spring-cloud.version}</version>\n"
             "\t\t\t\t<type>pom</type>\n\t\t\t\t<scope>import</scope>\n\t\t\t</dependency>\n")
CLOUD_PROPERTY = "\t\t<spring-cloud.version>2026.0.0</spring-cloud.version>\n"
WEB = "org.springframework.boot:spring-boot-starter-webmvc"
WEB_TEST = "org.springframework.boot:spring-boot-starter-webmvc-test"
SECURITY = "org.springframework.boot:spring-boot-starter-security"
SECURITY_TEST = "org.springframework.boot:spring-boot-starter-security-test"
CLOUD_CONFIG = "org.springframework.cloud:spring-cloud-starter-config"
