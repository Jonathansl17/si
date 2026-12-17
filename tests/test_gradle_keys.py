import unittest

from spring_init.gradle_keys import (bom_key, dependency_key, plugin_key, plugin_version,
                                     property_key)

WEB = ("implementation", "org.springframework.boot", "spring-boot-starter-webmvc")


class DependencyKeyTest(unittest.TestCase):
    def test_groovy_kotlin_and_versioned_notations_share_a_key(self):
        for text in ("implementation 'org.springframework.boot:spring-boot-starter-webmvc'",
                     'implementation("org.springframework.boot:spring-boot-starter-webmvc")',
                     "implementation 'org.springframework.boot:spring-boot-starter-webmvc:4.0'"):
            self.assertEqual(dependency_key(text), WEB)

    def test_map_and_platform_notations(self):
        self.assertEqual(dependency_key("runtimeOnly group: 'org.postgresql', name: 'postgresql'"),
                         ("runtimeOnly", "org.postgresql", "postgresql"))
        self.assertEqual(dependency_key('implementation(platform("g:bom:1"))'),
                         ("implementation", "g", "bom"))

    def test_unreadable_notations_have_no_key(self):
        for text in ("implementation project(':shared')", "implementation(libs.web)"):
            self.assertIsNone(dependency_key(text))


class OtherKeysTest(unittest.TestCase):
    def test_bom(self):
        text = 'mavenBom("org.springframework.cloud:spring-cloud-dependencies:${v}")'
        self.assertEqual(bom_key(text), ("org.springframework.cloud", "spring-cloud-dependencies"))

    def test_plugins(self):
        self.assertEqual(plugin_key("id 'org.springframework.boot' version '4.2.0'"),
                         "org.springframework.boot")
        self.assertEqual(plugin_key('kotlin("plugin.jpa") version "2.2.0"'),
                         "org.jetbrains.kotlin.plugin.jpa")
        self.assertEqual(plugin_key("java"), "java")
        self.assertIsNone(plugin_key("alias(libs.plugins.boot)"))
        self.assertEqual(plugin_version('id("x") version "1.2"'), "1.2")

    def test_properties(self):
        self.assertEqual(property_key("set('springCloudVersion', \"1\")", nested=True),
                         "springCloudVersion")
        self.assertEqual(property_key("foo = '1'", nested=True), "foo")
        self.assertEqual(property_key('extra["springCloudVersion"] = "1"', nested=False),
                         "springCloudVersion")
        self.assertIsNone(property_key("group = 'com.example'", nested=False))


if __name__ == "__main__":
    unittest.main()
